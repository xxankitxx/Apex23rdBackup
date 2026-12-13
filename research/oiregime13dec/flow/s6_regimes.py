"""13 Dec, flow step 6: causal flow regimes, every minute of every day -> labels.parquet, out/episodes.csv, out/regimes.txt

    py -3.13 research/oiregime13dec/flow/s6_regimes.py

Zone = strikes from one step in the money to four steps out (buckets atm + o13), calls and puts apart.
Trailing 15 minutes, rupees:  W writing, L long opening, S short covering, Q long liquidation (suffix c / p),
  nop = (W + L) - (S + Q)   net opening rupees of the side (> 0: its OI is being built)
  z   = (F[m] - F[m-15]) / (sd1 * sqrt(15)),  sd1 = sd of one-minute changes of F on the day so far (>= 20 minutes)
  act = zone turnover of the last 15 minutes / median of the same on the day so far (>= 15 earlier values)
Rules, first match wins (thresholds fixed before any outcome was looked at: z 1.0, act 0.6, persistence 3 minutes):
  z >= +1  (index pushing up; the CALL side is the one under threat)
     UP_CALLWRITE   nop_c > 0 and Wc > Lc     call writers adding into strength
     UP_CHASE       nop_c > 0 and Lc >= Wc    buyers chasing (aggressive call buying, OI rising)
     UP_SQUEEZE     nop_c <= 0 and Sc > Qc    short-covering squeeze (call OI falling, buyer-initiated)
     UP_TAKEPROFIT  nop_c <= 0 and Sc <= Qc   call longs selling out into strength
  z <= -1  the mirror on the PUT side: DN_PUTWRITE, DN_CHASE, DN_SQUEEZE, DN_TAKEPROFIT
  |z| < 1
     QUIET          act < 0.6
     LEAN_BOTH      nop_c > 0, nop_p > 0, Wc > Lc, Wp > Lp     writers leaning on both sides
     LIQUIDATION    nop_c < 0, nop_p < 0, Qc + Qp > Sc + Sp    both sides closing, seller-initiated
     NEUTRAL        anything else
  NA: a feed gap inside the window, or before 09:36.
regime = the minute's label; regime_on = the label once it has held 3 minutes in a row (else NONE); an EPISODE is a
run of >= 3 equal minutes, declared at its third minute (onset), duration = run length in minutes.
"""
import os
import numpy as np, pandas as pd
import flowlib as L

df = pd.read_parquet(os.path.join(L.OUT, "feat.parquet"))
rows, eps = [], []
for day, g in df.groupby("day"):
    g = g.reset_index(drop=True)
    ok = (~g.after_gap.values) & (g.minute.values >= 3)
    gap = L.trail((~ok).astype(float), 15) > 0
    def z15(q, s):
        return L.trail(np.where(ok, g[f"{q}_{s}_atm"].values + g[f"{q}_{s}_o13"].values, 0), 15)
    Wc, Lc, Sc, Qc = (z15(q, "c") for q in ("WR", "LO", "SC", "LL"))
    Wp, Lp, Sp, Qp = (z15(q, "p") for q in ("WR", "LO", "SC", "LL"))
    T15 = z15("V", "c") + z15("V", "p")
    nc, npp = Wc + Lc - Sc - Qc, Wp + Lp - Sp - Qp
    F = g.F.values
    r = np.diff(F, prepend=np.nan)
    sd1 = pd.Series(np.where(ok, r, np.nan)).expanding(20).std().values
    ret = np.full(L.M, np.nan); ret[15:] = F[15:] - F[:-15]
    z = ret / (sd1 * np.sqrt(15))
    med = pd.Series(np.where(gap | (g.minute.values < 17), np.nan, T15)).expanding(15).median().shift(1).values
    act = T15 / med
    lab = np.full(L.M, "NA", dtype=object)
    for m in range(21, L.M):
        if gap[m] or not np.isfinite(z[m]):
            continue
        if z[m] >= 1:
            lab[m] = ("UP_CALLWRITE" if Wc[m] > Lc[m] else "UP_CHASE") if nc[m] > 0 else ("UP_SQUEEZE" if Sc[m] > Qc[m] else "UP_TAKEPROFIT")
        elif z[m] <= -1:
            lab[m] = ("DN_PUTWRITE" if Wp[m] > Lp[m] else "DN_CHASE") if npp[m] > 0 else ("DN_SQUEEZE" if Sp[m] > Qp[m] else "DN_TAKEPROFIT")
        elif np.isfinite(act[m]) and act[m] < 0.6:
            lab[m] = "QUIET"
        elif nc[m] > 0 and npp[m] > 0 and Wc[m] > Lc[m] and Wp[m] > Lp[m]:
            lab[m] = "LEAN_BOTH"
        elif nc[m] < 0 and npp[m] < 0 and Qc[m] + Qp[m] > Sc[m] + Sp[m]:
            lab[m] = "LIQUIDATION"
        else:
            lab[m] = "NEUTRAL"
    run = np.ones(L.M, int)
    for m in range(1, L.M):
        run[m] = run[m - 1] + 1 if lab[m] == lab[m - 1] else 1
    on = np.where((run >= 3) & (lab != "NA"), lab, "NONE")
    onset = (run == 3) & (lab != "NA")
    for m in np.where(onset)[0]:
        e = m
        while e + 1 < L.M and lab[e + 1] == lab[m]:
            e += 1
        eps.append(dict(day=day, expiry_day=bool(g.expiry_day.iloc[0]), regime=lab[m], onset_minute=int(m),
                        onset_time=f"{9 + (15 + m) // 60:02d}:{(15 + m) % 60:02d}", duration=int(e - m + 3), F_onset=F[m], z=z[m],
                        nop_c_cr=nc[m] / L.CR, nop_p_cr=npp[m] / L.CR, Wc_cr=Wc[m] / L.CR, Lc_cr=Lc[m] / L.CR, Sc_cr=Sc[m] / L.CR, Qc_cr=Qc[m] / L.CR,
                        Wp_cr=Wp[m] / L.CR, Lp_cr=Lp[m] / L.CR, Sp_cr=Sp[m] / L.CR, Qp_cr=Qp[m] / L.CR,
                        move_15=g.move_15.iloc[m], move_30=g.move_30.iloc[m], move_60=g.move_60.iloc[m], range_30=g.range_30.iloc[m], eff_30=g.eff_30.iloc[m]))
    cum = lambda q, s: np.cumsum(np.where(ok, sum(g[f"{q}_{s}_{b}"].values for b in ("itm", "atm", "o13", "o4p")), 0)) / L.CR
    rows.append(pd.DataFrame(dict(
        day=day, minute=g.minute.values, expiry_day=g.expiry_day.values, F=F, z15=z, act15=act, sd1=sd1,
        wr_c_cr=Wc / L.CR, lo_c_cr=Lc / L.CR, sc_c_cr=Sc / L.CR, ll_c_cr=Qc / L.CR,
        wr_p_cr=Wp / L.CR, lo_p_cr=Lp / L.CR, sc_p_cr=Sp / L.CR, ll_p_cr=Qp / L.CR,
        nop_c_cr=nc / L.CR, nop_p_cr=npp / L.CR, turn15_cr=T15 / L.CR,
        dflow15=L.trail(np.where(ok, g.dflow_c.values + g.dflow_p.values, 0), 15),
        fflow15=L.trail(np.where(ok, g.fflow.values, 0), 15),
        cum_wr_c_cr=cum("WR", "c"), cum_lo_c_cr=cum("LO", "c"), cum_sc_c_cr=cum("SC", "c"), cum_ll_c_cr=cum("LL", "c"),
        cum_wr_p_cr=cum("WR", "p"), cum_lo_p_cr=cum("LO", "p"), cum_sc_p_cr=cum("SC", "p"), cum_ll_p_cr=cum("LL", "p"),
        gap=gap, regime=lab, regime_on=on, episode_onset=onset, run=run,
        move_5=g.move_5.values, move_15=g.move_15.values, move_30=g.move_30.values, move_60=g.move_60.values,
        range_30=g.range_30.values, eff_30=g.eff_30.values)))
lb = pd.concat(rows, ignore_index=True)
ep = pd.DataFrame(eps)
ep["disc"] = ep.day <= "2026-11-20"
ep.to_csv(os.path.join(L.OUT, "episodes.csv"), index=False)
OUTC = ["move_5", "move_15", "move_30", "move_60", "range_30", "eff_30"]
lb.drop(columns=OUTC).to_parquet(os.path.join(L.HERE, "labels.parquet"))
lb.to_parquet(os.path.join(L.OUT, "labels_with_outcomes.parquet"))

# ───────── evaluation ─────────
out = []
P = out.append
lb["disc"] = lb.day <= "2026-11-20"
lb["nrange"] = lb.range_30 / (lb.sd1 * np.sqrt(30))
lb["amove"] = lb.move_30.abs() / (lb.sd1 * np.sqrt(30))
lb["pr15"] = lb.groupby("day").F.transform(lambda x: x.rolling(16).max() - x.rolling(16).min()) / (lb.sd1 * np.sqrt(15))
kind = lb.groupby("day").expiry_day.first()
def partner(d):
    same = [x for x in L.DAYS if kind[x] == kind[d]]
    return same[(same.index(d) + 1) % len(same)]
pl = lb[["day", "minute", "regime_on"]].rename(columns=dict(day="pday", regime_on="pl_regime"))
lb["pday"] = lb.day.map(partner)
lb = lb.merge(pl, on=["pday", "minute"], how="left")
def resid(X):
    """nrange with the price-only part taken out: residual of a pooled line on the last 15 minutes' own range"""
    ok = np.isfinite(X.nrange) & np.isfinite(X.pr15)
    b = np.polyfit(X.pr15[ok], X.nrange[ok], 1)
    return X.nrange - np.polyval(b, X.pr15)
REG = ["UP_CALLWRITE", "UP_CHASE", "UP_SQUEEZE", "UP_TAKEPROFIT", "DN_PUTWRITE", "DN_CHASE", "DN_SQUEEZE", "DN_TAKEPROFIT", "QUIET", "LEAN_BOTH", "LIQUIDATION", "NEUTRAL"]
P("share of labelled minutes by regime (regime_on), episodes a day, median duration (minutes)")
for lab_, A, E in (("DISCOVERY", lb[lb.disc], ep[ep.disc]), ("HELD-BACK", lb[~lb.disc], ep[~ep.disc])):
    for exn, sel in (("normal", False), ("expiry", True)):
        B, EE = A[(A.expiry_day == sel) & (A.regime != "NA")], E[E.expiry_day == sel]
        nd = B.day.nunique()
        P(f" {lab_} {exn} ({nd} days): " + "  ".join(f"{r} {100 * (B.regime_on == r).mean():.1f}%/{(EE.regime == r).sum() / nd:.1f}/{EE[EE.regime == r].duration.median():.0f}" for r in REG))
lb["gen"] = lb.regime_on.str.replace("UP_CALLWRITE", "WRITE").str.replace("DN_PUTWRITE", "WRITE").str.replace("UP_", "").str.replace("DN_", "")
lb["dirn"] = np.where(lb.regime_on.str.startswith("UP_"), 1.0, np.where(lb.regime_on.str.startswith("DN_"), -1.0, np.nan))
ep["gen"] = ep.regime.str.replace("UP_CALLWRITE", "WRITE").str.replace("DN_PUTWRITE", "WRITE").str.replace("UP_", "").str.replace("DN_", "")
ep["dirn"] = np.where(ep.regime.str.startswith("UP_"), 1.0, np.where(ep.regime.str.startswith("DN_"), -1.0, np.nan))
for lab_, A, E in (("DISCOVERY", lb[lb.disc], ep[ep.disc]), ("HELD-BACK", lb[~lb.disc], ep[~ep.disc])):
    for exn, sel in (("normal", False), ("expiry", True)):
        B, EE = A[A.expiry_day == sel], E[E.expiry_day == sel]
        P(f"\n=== {lab_} {exn} days: TREND regimes. outcome = direction x move_h (points; + = the push continued). Baseline = all trend minutes/onsets whatever the flow ===")
        T = B[B.dirn.notna()]; TE = EE[EE.dirn.notna()]
        for unit, X in (("onsets", TE), ("minutes", T)):
            P(f" [{unit}] all trend: n={len(X)} on {X.day.nunique()} days | " + " | ".join(f"d x move_{h} {L.fmt(L.boot_mean(X.day, X.dirn * X[f'move_{h}']))}" for h in (15, 30, 60)) + f" | range_30 {X.range_30.mean():.0f} eff_30 {X.eff_30.mean():.3f}")
            for gname in ("WRITE", "CHASE", "SQUEEZE", "TAKEPROFIT"):
                C = X[X.gen == gname]
                P(f"   {gname:10s} n={len(C):5d} days {C.day.nunique():2d} | " + " | ".join(f"move_{h} {C.dirn.mul(C[f'move_{h}']).mean():+6.1f}, vs rest {L.fmt(L.boot_diff(X.day, X.dirn * X[f'move_{h}'], X.gen == gname))}" for h in (15, 30, 60))
                  + f" | range_30 vs rest {L.fmt(L.boot_diff(X.day, X.range_30, X.gen == gname))} | eff_30 vs rest {L.fmt(L.boot_diff(X.day, X.eff_30, X.gen == gname))}")
        # by direction, per-day sign test on onsets for the two writer regimes
        for r in ("UP_CALLWRITE", "DN_PUTWRITE", "UP_SQUEEZE", "DN_SQUEEZE", "UP_CHASE", "DN_CHASE"):
            C = TE[TE.regime == r]
            per = C.groupby("day").apply(lambda x: (x.dirn * x.move_30).mean())
            k, n, pv = L.sign_test(per.values)
            P(f"   {r:13s} onsets n={len(C):3d}: d x move_30 mean {np.nanmean(C.dirn * C.move_30):+.1f}; day means positive on {k}/{n} days (p={pv:.2f})")
        P(f"=== {lab_} {exn} days: NON-TREND regimes against NEUTRAL (minutes with |z|<1). nrange = range_30/(sd1*sqrt(30)), amove = |move_30|/(sd1*sqrt(30)) ===")
        Nn = B[B.regime_on.isin(["QUIET", "LEAN_BOTH", "LIQUIDATION", "NEUTRAL"])]
        P(f"   NEUTRAL     n={int((Nn.regime_on == 'NEUTRAL').sum())} nrange {Nn[Nn.regime_on == 'NEUTRAL'].nrange.mean():.3f} eff_30 {Nn[Nn.regime_on == 'NEUTRAL'].eff_30.mean():.3f} amove {Nn[Nn.regime_on == 'NEUTRAL'].amove.mean():.3f} range_30 {Nn[Nn.regime_on == 'NEUTRAL'].range_30.mean():.1f}")
        for r in ("QUIET", "LEAN_BOTH", "LIQUIDATION"):
            X = Nn[Nn.regime_on.isin([r, "NEUTRAL"])]
            Xp = B[B.pl_regime.isin([r, "NEUTRAL"])]
            C = X[X.regime_on == r]
            P(f"   {r:11s} n={len(C):5d} days {C.day.nunique():2d} range_30 {C.range_30.mean():.1f} | nrange vs NEUTRAL {L.fmt(L.boot_diff(X.day, X.nrange, X.regime_on == r))} | eff_30 {L.fmt(L.boot_diff(X.day, X.eff_30, X.regime_on == r))} | amove {L.fmt(L.boot_diff(X.day, X.amove, X.regime_on == r))}"
              f" | nrange at equal past range {L.fmt(L.boot_diff(X.day, resid(X), X.regime_on == r))}"
              f" || placebo (other day's label) nrange {L.fmt(L.boot_diff(Xp.day, Xp.nrange, Xp.pl_regime == r))} | eff_30 {L.fmt(L.boot_diff(Xp.day, Xp.eff_30, Xp.pl_regime == r))}")
open(os.path.join(L.OUT, "regimes.txt"), "w").write("\n".join(out))
