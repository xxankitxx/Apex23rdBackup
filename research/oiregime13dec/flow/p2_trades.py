"""13 Dec, flow desk PHASE 2: the Conductor's 257 trades against the frozen flow state.   -> trades_joined.parquet, out/phase2.txt
    py -3.13 research/oiregime13dec/flow/p2_trades.py

State of a trade = labels.parquet row at minute m = floor(trig_sec/60) of its day (as of second 60m <= trig_sec).
labels.parquet is not changed. Before 09:36 (m < 21) or inside a feed gap the regime is NA: no rule refuses there.
sgn = +1 for a CE buy, -1 for a PE buy. 'behind' = the option type left behind by the trade's direction (puts for a
CE buy, calls for a PE buy); 'ahead' = the type the move runs into (calls for CE, puts for PE).
  nop_behind, nop_ahead = net opening rupees (crore, 15 min) of those types; z_with = sgn*z15; dflow_with = sgn*dflow15;
  fflow_with = sgn*fflow15; regime_rel = WITH / AGAINST (a confirmed UP_* or DN_* regime_on) / the non-trend label / NONE / NA.
  R5, R15 = sum of the bought option's premium-response residual (rupees; s3_walls.py `res`) over the 5 and 15 minutes
  ending at m; e15 = the strike-specific part; wall_* = the opposing wall ahead (cwall for CE, pwall for PE) at m.

B. PRE-REGISTERED (written before any ret_pct or lost value was read; each is a REFUSE rule; True = refuse)
  B1 not_built     phase-1: on a push the money is rebuilt behind the move. Rule: refuse a buy when the money behind is
                   NOT being built (nop_behind <= 0). Phase 1 found no forecast value, so the expected result is nothing.
  B2 wall_writers  phase-1 H2 (same sign, not established): writing above buying in the wall strike's opening flow ->
                   fewer breaches. Rule, breakout books only (noise_brk, spot_orb45): refuse when the opposing wall is
                   0 < dist <= 75 points ahead, on tape, and its 15-minute wr_share > 0.5.
  B3a held_down5   refuse when the bought option's residual over the last 5 minutes R5 < 0 (premium held down).
  B3b held_down15  the same over 15 minutes, R15 < 0.
  B4 regime_against refuse when regime_on is a confirmed trend regime in the other direction (UP_* for a PE, DN_* for a CE).
C. SEARCH: ten further refuse rules, each written here with its reason BEFORE testing on discovery; all ten are reported
   and each is applied once to held-back whatever discovery says.
  C1 z_against        z_with <= -1: buying against a 1-sd 15-minute push (price-only yardstick for the others)
  C2 ahead_built      nop_ahead > 0: the type ahead is still being opened (cap being built over a CE, floor under a PE)
  C3 dflow_against    dflow_with < 0: signed option delta flow of the last 15 minutes against the trade
  C4 fflow_against    fflow_with < 0: futures signed flow against the trade
  C5 quiet            regime_on == QUIET: no turnover, no follow-through expected
  C6 late_chase       z_with >= 1.5 and nop_behind > 0: the move is made and the money already rebuilt behind it
  C7 lean_or_liq      regime_on in (LEAN_BOTH, LIQUIDATION)
  C8 climax           act15 > 2: turnover climax
  C9 day_cap          the day's cumulative net opening of the type ahead exceeds that of the type behind
  C10 supply          e15 < 0 and dflow_with < 0: the option's own strike offered and the flow against
X1 low_activity_posthoc: act15 < 0.6. NOT pre-registered and NOT one of the ten: it was noticed in table A after both
   columns had been seen. Reported as a description only.
D. Permutation: refuse the same number per book at random 10,000 times (held-back); share of draws whose refused sum is
   as low as or lower than the rule's. Day-cluster bootstrap interval of the refused sum.
"""
import os
import numpy as np, pandas as pd
import flowlib as L

T = pd.read_parquet(os.path.join(L.PAN, "trades.parquet")).reset_index(drop=True)
lab = pd.read_parquet(os.path.join(L.HERE, "labels.parquet"))
mn = pd.read_parquet(os.path.join(L.PAN, "minute.parquet"), columns=["day", "minute", "cwall_K", "pwall_K", "cwall_dist", "pwall_dist"])
T["minute"] = (T.trig_sec // 60).astype(int)
J = T.merge(lab.drop(columns=["expiry_day"]), on=["day", "minute"], how="left").merge(mn, on=["day", "minute"], how="left")
assert len(J) == len(T)
sg = np.where(J.side == "CE", 1.0, -1.0)
J["sgn"] = sg
J["disc"] = J.day <= "2026-11-20"
J["nop_behind"] = np.where(sg > 0, J.nop_p_cr, J.nop_c_cr)
J["nop_ahead"] = np.where(sg > 0, J.nop_c_cr, J.nop_p_cr)
J["z_with"] = sg * J.z15
J["dflow_with"] = sg * J.dflow15
J["fflow_with"] = sg * J.fflow15
cumc = J.cum_lo_c_cr + J.cum_wr_c_cr - J.cum_sc_c_cr - J.cum_ll_c_cr
cump = J.cum_lo_p_cr + J.cum_wr_p_cr - J.cum_sc_p_cr - J.cum_ll_p_cr
J["cum_ahead"] = np.where(sg > 0, cumc, cump); J["cum_behind"] = np.where(sg > 0, cump, cumc)
known = (J.regime != "NA") & J.regime.notna()
J["state_known"] = known
up, dn = J.regime_on.str.startswith("UP_"), J.regime_on.str.startswith("DN_")
J["regime_rel"] = np.where(~known, "NA", np.where((up & (sg > 0)) | (dn & (sg < 0)), "WITH", np.where(up | dn, "AGAINST", J.regime_on)))
# the bought option's residuals and the opposing wall's opening flow
R5, R15, E15, WK, WD, WS, PX30 = [], [], [], [], [], [], []
cache = {}
for r in J.itertuples():
    if r.day not in cache:
        cache = {r.day: (L.flow(r.day), np.load(os.path.join(L.OUT, f"resid_{r.day}.npz")))}
    f, rs = cache[r.day]
    K = f["K"]; s = 0 if r.side == "CE" else 1; m = r.minute
    j = np.where(K == r.strike)[0]
    if len(j) and m >= 5:
        x = rs["res"][max(m - 14, 1):m + 1, j[0], s]
        R5.append(np.nansum(x[-5:]) if np.isfinite(x[-5:]).sum() >= 4 else np.nan)
        R15.append(np.nansum(x) if (m >= 15 and np.isfinite(x).sum() >= 12) else np.nan)
        e = rs["e"][max(m - 14, 1):m + 1, j[0], s]
        E15.append(np.nansum(e) if (m >= 15 and np.isfinite(e).sum() >= 12) else np.nan)
    else:
        R5.append(np.nan); R15.append(np.nan); E15.append(np.nan)
    wk = r.cwall_K if s == 0 else r.pwall_K
    wd = r.cwall_dist if s == 0 else r.pwall_dist
    jw = np.where(K == wk)[0]
    if len(jw) and m >= 15:
        w = f["WR_r"][m - 14:m + 1, jw[0], s].sum(); l = f["LO_r"][m - 14:m + 1, jw[0], s].sum()
        WS.append(w / (w + l) if w + l > 0 else np.nan)
    else:
        WS.append(np.nan)
    WK.append(wk); WD.append(wd)
J["R5"], J["R15"], J["e15"], J["wall_K"], J["wall_dist"], J["wall_wr_share"] = R5, R15, E15, WK, WD, WS
# ── rules (True = refuse) ──
k = known.values
RULES = dict(
    B1_not_built=k & (J.nop_behind <= 0),
    B2_wall_writers=J.book.isin(["noise_brk", "spot_orb45"]) & (J.wall_dist > 0) & (J.wall_dist <= 75) & (J.wall_wr_share > 0.5),
    B3a_held_down5=J.R5 < 0,
    B3b_held_down15=J.R15 < 0,
    B4_regime_against=J.regime_rel == "AGAINST",
    C1_z_against=k & (J.z_with <= -1),
    C2_ahead_built=k & (J.nop_ahead > 0),
    C3_dflow_against=k & (J.dflow_with < 0),
    C4_fflow_against=k & (J.fflow_with < 0),
    C5_quiet=J.regime_on == "QUIET",
    C6_late_chase=k & (J.z_with >= 1.5) & (J.nop_behind > 0),
    C7_lean_or_liq=J.regime_on.isin(["LEAN_BOTH", "LIQUIDATION"]),
    C8_climax=k & (J.act15 > 2),
    C9_day_cap=k & (J.cum_ahead > J.cum_behind),
    C10_supply=(J.e15 < 0) & k & (J.dflow_with < 0),
    X1_low_activity_posthoc=k & (J.act15 < 0.6),
)
for n, v in RULES.items():
    J[n] = np.asarray(v, bool)
keep = ["day", "kind", "book", "side", "strike", "seq", "trig_sec", "minute", "expiry_day", "disc", "ret_pct", "lost", "state_known",
        "regime", "regime_on", "regime_rel", "z15", "act15", "nop_c_cr", "nop_p_cr", "nop_behind", "nop_ahead", "z_with", "dflow15", "fflow15",
        "dflow_with", "fflow_with", "cum_ahead", "cum_behind", "R5", "R15", "e15", "wall_K", "wall_dist", "wall_wr_share"] + list(RULES)
J[keep].to_parquet(os.path.join(L.HERE, "trades_joined.parquet"))

out = []
P = out.append
def line(X):
    return f"{len(X):3d} trades, {int(X.lost.sum()):3d} lost, sum {X.ret_pct.sum():+8.1f}, mean {X.ret_pct.mean() if len(X) else float('nan'):+6.2f}"
P(f"ALL: disc {line(J[J.disc])} | held {line(J[~J.disc])};  state known for {int(k.sum())} of {len(J)} trades (disc {int((k & J.disc).sum())}, held {int((k & ~J.disc).sum())})")
# ── A. describe ──
def table(col, title, by_book=True):
    P(f"\n-- A. {title}")
    for v in sorted(J[col].astype(str).unique()):
        X = J[J[col].astype(str) == v]
        P(f"  {v:14s} disc {line(X[X.disc])} | held {line(X[~X.disc])}")
        if by_book:
            for b in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"):
                Y = X[X.book == b]
                if len(Y):
                    P(f"      {b:11s} disc {line(Y[Y.disc])} | held {line(Y[~Y.disc])}")
J["A_behind"] = np.where(~k, "NA", np.where(J.nop_behind > 0, "behind built", "behind not built"))
J["A_ahead"] = np.where(~k, "NA", np.where(J.nop_ahead <= 0, "ahead closing", "ahead opening"))
J["A_2x2"] = np.where(~k, "NA", J.A_behind + " / " + J.A_ahead)
J["A_z"] = np.where(~k, "NA", np.where(J.z_with >= 1, "push with", np.where(J.z_with <= -1, "push against", "no push")))
J["A_dflow"] = np.where(~k, "NA", np.where(J.dflow_with > 0, "opt flow with", "opt flow against"))
J["A_fflow"] = np.where(~k, "NA", np.where(J.fflow_with > 0, "fut flow with", "fut flow against"))
J["A_R15"] = np.where(J.R15.isna(), "NA", np.where(J.R15 < 0, "held down 15", "held up 15"))
J["A_R5"] = np.where(J.R5.isna(), "NA", np.where(J.R5 < 0, "held down 5", "held up 5"))
J["A_act"] = np.where(~k | J.act15.isna(), "NA", np.where(J.act15 < 0.6, "act < 0.6", np.where(J.act15 > 2, "act > 2", "act 0.6-2")))
for col, title in (("regime_rel", "regime at entry, with or against the trade's side"), ("regime_on", "raw confirmed regime"),
                   ("A_behind", "money behind the move"), ("A_ahead", "money ahead of the move"), ("A_2x2", "behind x ahead"),
                   ("A_z", "15-minute push"), ("A_dflow", "option delta flow"), ("A_fflow", "futures flow"),
                   ("A_R5", "bought option's premium, last 5 min"), ("A_R15", "bought option's premium, last 15 min"), ("A_act", "zone activity")):
    table(col, title, by_book=col in ("regime_rel", "A_behind", "A_R15", "A_z"))
J["A_exp"] = np.where(J.expiry_day, "expiry", "normal")
for ex in ("normal", "expiry"):
    P(f"\n-- A. money behind, {ex} days only")
    for v in ("behind built", "behind not built"):
        X = J[(J.A_behind == v) & (J.A_exp == ex)]
        P(f"  {v:18s} disc {line(X[X.disc])} | held {line(X[~X.disc])}")
# ── B, C, D ──
rng = np.random.default_rng(11)
def rule_report(name):
    ref = J[name].values
    P(f"\n-- {name}")
    for labl, part in (("disc", J.disc.values), ("held", ~J.disc.values)):
        X = J[part & ref]; A = J[part & ~ref]; Al = J[part]
        P(f"  {labl}: refused {len(X):3d}: LOSERS {int(X.lost.sum()):3d}, winners {int((X.ret_pct > 0).sum()):3d}, flat {int(((~X.lost) & (X.ret_pct <= 0)).sum())}, sum of refused {X.ret_pct.sum():+8.1f}"
          f" | account after: {len(A):3d} trades, {int(A.lost.sum()):3d} lost, sum {A.ret_pct.sum():+8.1f} (before: {len(Al)}, {int(Al.lost.sum())} lost, {Al.ret_pct.sum():+.1f})")
    H = J[~J.disc.values].reset_index(drop=True); rh = H[name].values
    if rh.sum() == 0:
        P("  held: nothing refused"); return
    actual = H.ret_pct.values[rh].sum()
    sims = np.zeros(10000)
    for b in H.book.unique():
        ix = np.where(H.book.values == b)[0]; nb = int(rh[ix].sum())
        if nb:
            r = H.ret_pct.values[ix]
            sims += np.array([r[rng.permutation(len(ix))[:nb]].sum() for _ in range(10000)])
    days = H.day.values; u, inv = np.unique(days, return_inverse=True)
    dsum = np.bincount(inv, H.ret_pct.values * rh, len(u))
    bs = dsum[rng.integers(0, len(u), (4000, len(u)))].sum(1)
    P(f"  held: refused sum {actual:+.1f}; random same-count-per-book refusals as low or lower in {100 * (sims <= actual).mean():.1f} % of 10,000 draws (random mean {sims.mean():+.1f});"
      f" day-cluster 95 % interval of the refused sum [{np.percentile(bs, 2.5):+.1f}, {np.percentile(bs, 97.5):+.1f}]")
P("\n==== B. PRE-REGISTERED RULES ====")
for n in RULES:
    if n.startswith("C1_"):
        P("\n==== C. TEN SEARCH RULES (written before testing; discovery first, held-back once) ====")
    rule_report(n)
# ── E. onsets as entries: F yardstick ──
P("\n==== E. a buy in the regime's direction at its onset: direction x move_h of F, points ====")
ep = pd.read_csv(os.path.join(L.OUT, "episodes.csv"))
ep["dirn"] = np.where(ep.regime.str.startswith("UP_"), 1.0, np.where(ep.regime.str.startswith("DN_"), -1.0, np.nan))
ep = ep[ep.dirn.notna()]
ep["gen"] = ep.regime.str.replace("UP_CALLWRITE", "WRITE").str.replace("DN_PUTWRITE", "WRITE").str.replace("UP_", "").str.replace("DN_", "")
for labl, A in (("disc", ep[ep.disc]), ("held", ep[~ep.disc])):
    for g in ("ALL TREND ONSETS (price-only baseline)", "SQUEEZE", "CHASE", "WRITE", "TAKEPROFIT"):
        X = A if g.startswith("ALL") else A[A.gen == g]
        P(f"  {labl} {g:40s} n={len(X):3d} days {X.day.nunique():2d} | " + " | ".join(f"move_{h} {L.fmt(L.boot_mean(X.day, X.dirn * X[f'move_{h}']))}, up {int((X.dirn * X[f'move_{h}'] > 0).sum())}/{int(X[f'move_{h}'].notna().sum())}" for h in (15, 30, 60)))
# ── F. anatomy ──
P("\n==== F. held-back: 10 biggest losers and 10 biggest winners ====")
H = J[~J.disc].sort_values("ret_pct")
lb = lab.set_index(["day", "minute"])
def pic(r):
    def at(m):
        try:
            x = lb.loc[(r.day, m)]
            a, b = (x.nop_c_cr, x.nop_p_cr) if r.sgn > 0 else (x.nop_p_cr, x.nop_c_cr)
            return f"{x.regime_on}, z_with {r.sgn * x.z15:+.1f}, ahead {a:+.0f} behind {b:+.0f}"
        except KeyError:
            return "n/a"
    return (f"{r.day}{' exp' if r.expiry_day else ''} {9 + (15 + r.minute) // 60:02d}:{(15 + r.minute) % 60:02d} {r.book} {r.side} {r.strike} ret {r.ret_pct:+.1f} | entry: {at(r.minute)},"
            f" R15 {r.R15:+.1f} | -15 min: {at(r.minute - 15) if r.minute >= 36 else 'n/a'} | -30 min: {at(r.minute - 30) if r.minute >= 51 else 'n/a'} | flags: " + ",".join(n.split('_')[0] for n in RULES if getattr(r, n)))
for r in H.head(10).itertuples(): P("  L " + pic(r))
for r in H.tail(10).iloc[::-1].itertuples(): P("  W " + pic(r))
open(os.path.join(L.OUT, "phase2.txt"), "w").write("\n".join(out))
print("\n".join(l for l in out if True))
