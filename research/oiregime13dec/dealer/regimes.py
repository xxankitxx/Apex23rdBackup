"""13 Dec, dealer angle, step 6: causal hedging regimes, their onsets, and what the index did in each.

    py -3.13 research/oiregime13dec/dealer/regimes.py disc      (fit thresholds on discovery, show discovery only)
    py -3.13 research/oiregime13dec/dealer/regimes.py all       (frozen thresholds -> labels.parquet, both columns)

State at minute m (all known at m):
  zf        = (F - X_flip) / em_exp        X_flip = zero of B(X) = sum (OI_call - OI_put) gamma_K(X) nearest F
  peak_ratio= A(F) / max_X A(X)            A(X) = sum (OI_call + OI_put) gamma_K(X)
  clock     = |charm_cp| / gex_tot / em_1h   delta that decays in an hour (call-minus-put book), in index points of
                                             gamma, over the one-sigma implied move of an hour, em_1h = sqrt(60 var_min)
  K*, wstar = the strike with the largest OI x gamma within 75 points of F, and its share of all OI x gamma
Raw state, first rule that fires (minute >= 5):
  PIN      sess_left <= 1 and minute >= 195 and |F - K*| <= 12.5 and wstar >= TH_PIN
  CLOCK    clock >= 1
  VACUUM   peak_ratio < TH_VAC
  PUT_SIDE zf <= TH_LO          (put gamma dominates at F; "short-gamma trend" if hedgers are long calls, short puts)
  CALL_SIDE zf >= TH_HI         (call gamma dominates; "long-gamma damp" under the same convention)
  BALANCED otherwise
Label = raw state once it has held 10 consecutive minutes (onset = that 10th minute); it stays until another raw
state has held 10 consecutive minutes. Before the first confirmation the label is NONE.
TH_LO, TH_HI = lower and upper terciles of zf on discovery normal days; TH_VAC = 10th percentile of peak_ratio on
discovery days; TH_PIN = median wstar on discovery days with sess_left <= 1, minute >= 195. Frozen in thresholds.json.
"""
import json
import sys
import numpy as np
import pandas as pd
import lib as L
import conv_test as C

HOLD = 10
ORDER = ["PIN", "CLOCK", "VACUUM", "PUT_SIDE", "CALL_SIDE", "BALANCED", "NONE"]


def add_vars(s):
    s = s.copy()
    s["zf"] = (s.flip_dist / s.em_exp).clip(-3, 3)
    s["em_1h"] = np.sqrt(60 * s.var_min)
    s["em_30"] = np.sqrt(30 * s.var_min)
    s["clock"] = (s.charm_cp.abs() / s.gex_tot) / s.em_1h
    s["cp_share"] = s.gex_cp / s.gex_tot
    return s


def raw_state(s, th):
    r = np.full(len(s), "BALANCED", dtype=object)
    r[(s.zf >= th["TH_HI"]).values] = "CALL_SIDE"
    r[(s.zf <= th["TH_LO"]).values] = "PUT_SIDE"
    r[(s.peak_ratio < th["TH_VAC"]).values] = "VACUUM"
    r[(s.clock >= 1).values] = "CLOCK"
    pin = (s.sess_left <= 1) & (s.minute >= 195) & ((s.F - s.kstar).abs() <= 12.5) & (s.wstar_share >= th["TH_PIN"])
    r[pin.values] = "PIN"
    r[(s.minute < 5).values | ~np.isfinite(s.F.values) | ~np.isfinite(s.zf.values)] = "NONE"
    return r


def confirm(raw):
    out, cur, run, last = [], "NONE", 0, None
    for x in raw:
        run = run + 1 if x == last else 1
        last = x
        if x != "NONE" and x != cur and run >= HOLD:
            cur = x
        out.append(cur)
    return out


def episodes(s):
    E = []
    for day, g in s.groupby("day"):
        lab = g.regime.values
        st = 0
        for i in range(1, len(lab) + 1):
            if i == len(lab) or lab[i] != lab[st]:
                if lab[st] != "NONE":
                    a, b = g.iloc[st], g.iloc[i - 1]
                    f = g.F.values[st:i]
                    d = np.diff(f)
                    d = d[np.isfinite(d)]
                    E.append(dict(day=day, regime=lab[st], onset_min=int(a.minute), onset=f"{9 + (15 + int(a.minute)) // 60:02d}:{(15 + int(a.minute)) % 60:02d}",
                                  dur_min=i - st, F_on=a.F, F_off=b.F, move=b.F - a.F, range=np.nanmax(f) - np.nanmin(f),
                                  eff=abs(b.F - a.F) / np.abs(d).sum() if len(d) and np.abs(d).sum() > 0 else np.nan,
                                  ac1=(d[:-1] * d[1:]).sum() / (d * d).sum() if len(d) > 5 else np.nan,
                                  rv_iv=(d * d).sum() / g.var_min.values[st:i - 1].sum() if i - st > 5 else np.nan,
                                  zf_on=a.zf, cp_share_on=a.cp_share, gex_lots_on=a.gex_tot / L.LOT, kstar_on=a.kstar,
                                  expiry_day=bool(a.expiry_day), sess_left=int(a.sess_left)))
                st = i
    return pd.DataFrame(E)


def outcome_table(s, tag):
    """per regime: day-level means of the standard forward outcomes of its minutes, then mean over days"""
    q = s[(s.regime != "NONE") & np.isfinite(s.rv_30) & (s.gapf == 0)]
    rows = []
    for reg, g in q.groupby("regime"):
        per = g.groupby("day").apply(lambda d: pd.Series(dict(
            n=len(d), range_30=(d.range_30 / d.em_30).mean(), eff_30=d.eff_30.mean(), ac_30=d.cross_30.sum() / d.rv_30.sum(),
            rv_iv=d.rv_30.sum() / (30 * d.var_min).sum(), resid=d.y1_resid.mean(), absmove_30=(d.move_30.abs() / d.em_30).mean(),
            move_30=d.move_30.mean(), move_60=d.move_60.mean())))
        pt, lo, hi = L.boot_days(g[np.isfinite(g.y1_resid)], lambda d: d.groupby("day").y1_resid.mean().mean(), n=1000)
        k, n, pv = L.sign_test(per.resid.values)
        rows.append(dict(set=tag, regime=reg, days=len(per), minutes=int(per.n.sum()), range30_em=per.range_30.mean(), eff_30=per.eff_30.mean(),
                         ac_30=per.ac_30.mean(), rv_iv=per.rv_iv.mean(), resid_lnrv=pt, r_lo=lo, r_hi=hi, days_resid_pos=k, days_n=n, sign_p=pv,
                         move_30=per.move_30.mean(), move_60=per.move_60.mean()))
    t = pd.DataFrame(rows)
    return t.set_index("regime").reindex([o for o in ORDER if o in set(t.regime)]).reset_index()


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "disc"
    s = add_vars(pd.read_parquet(L.HERE + "/state.parquet"))
    disc = s[s.day <= L.DISCOVERY_LAST]
    dn = disc[~disc.expiry_day & (disc.minute >= 5)]
    th = dict(TH_LO=float(dn.zf.quantile(1 / 3)), TH_HI=float(dn.zf.quantile(2 / 3)),
              TH_VAC=float(disc[disc.minute >= 5].peak_ratio.quantile(0.10)),
              TH_PIN=float(disc[(disc.sess_left <= 1) & (disc.minute >= 195)].wstar_share.median()))
    json.dump(th, open(L.HERE + "/thresholds.json", "w"), indent=1)
    print("thresholds (discovery):", {k: round(v, 4) for k, v in th.items()})
    s["raw"] = raw_state(s, th)
    s["regime"] = np.concatenate([confirm(g.raw.values) for _, g in s.groupby("day", sort=False)])
    s["gapf"] = s.groupby("day").after_gap.transform(lambda a: a[::-1].rolling(31, min_periods=1).max()[::-1])
    # baseline residual of ln(rv_30 / implied): the baseline is fitted on discovery days and applied everywhere
    s["hour"] = np.minimum(s.minute // 60, 5)
    s["y1"] = np.log(s.rv_30 / (30 * s.var_min))
    fit = s[(s.day <= L.DISCOVERY_LAST) & np.isfinite(s.y1) & np.isfinite(s.atm_iv) & (s.gapf == 0) & (s.minute >= 5)]
    b = np.linalg.lstsq(C.base_matrix(fit), fit.y1.values, rcond=None)[0]
    okv = np.isfinite(s.atm_iv.values)
    s["y1_resid"] = np.nan
    s.loc[okv, "y1_resid"] = s.y1.values[okv] - C.base_matrix(s[okv]) @ b
    pd.set_option("display.width", 250)
    sets = [("disc", s.day <= L.DISCOVERY_LAST)] + ([("held", s.day > L.DISCOVERY_LAST)] if which == "all" else [])
    T = []
    for nm, sel in sets:
        d = s[sel]
        print(f"\n{nm}: share of labelled minutes by regime, normal | expiry")
        print(pd.crosstab(d.regime, d.expiry_day, normalize="columns").round(3).to_string())
        for sub, dd in (("normal", d[~d.expiry_day]), ("expiry", d[d.expiry_day])):
            t = outcome_table(dd, f"{nm}/{sub}")
            T.append(t)
            print(t.round(3).to_string(index=False))
        # the one contrast the conventions care about: CALL_SIDE minus PUT_SIDE, normal days
        dd = d[~d.expiry_day & (d.gapf == 0) & np.isfinite(d.y1_resid) & d.regime.isin(["CALL_SIDE", "PUT_SIDE"])]
        def contrast(q, col="y1_resid"):
            m = q.groupby(["regime", "day"])[col].mean().groupby("regime").mean()
            return m.get("CALL_SIDE", np.nan) - m.get("PUT_SIDE", np.nan)
        for col, lab in (("y1_resid", "ln rv/iv beyond baseline"), ("ac_30", "ac_30"), ("eff_30", "eff_30")):
            q = dd[np.isfinite(dd[col])]
            pt, lo, hi = L.boot_days(q, lambda t: contrast(t, col), n=1000)
            print(f"  {nm} normal days CALL_SIDE - PUT_SIDE, {lab}: {pt:.3f} [{lo:.3f}, {hi:.3f}]  days {q.day.nunique()}")
        print(f"  {nm} clock: max {d.clock.max():.2f}, 99th pct {d.clock.quantile(.99):.2f}, minutes with clock >= 1: {int((d.clock >= 1).sum())}"
              f" (expiry days {int(((d.clock >= 1) & d.expiry_day).sum())})")
        # the directional leg of CLOCK and of the sides
        for reg in ("CLOCK", "PUT_SIDE", "CALL_SIDE", "PIN"):
            g = d[(d.regime == reg) & np.isfinite(d.move_30)]
            if len(g):
                per = g.groupby("day").move_30.mean()
                k, n, pv = L.sign_test(per.values)
                print(f"  {nm} {reg:9s} mean move_30 per day: {per.mean():7.2f} pts, days up {k}/{n}, sign p {pv:.3f}")
    E = episodes(s)
    E["set"] = np.where(E.day <= L.DISCOVERY_LAST, "disc", "held")
    show = E if which == "all" else E[E.set == "disc"]
    print("\nepisodes:", len(show), " per day median", show.groupby("day").size().median())
    print(show.groupby(["set", "regime"]).agg(n=("day", "size"), days=("day", "nunique"), dur=("dur_min", "median"), eff=("eff", "median"),
                                               ac1=("ac1", "median"), rv_iv=("rv_iv", "median")).round(3).to_string())
    if which == "all":
        pd.concat(T).to_csv(L.HERE + "/regime_outcomes.csv", index=False)
        E.to_csv(L.HERE + "/episodes.csv", index=False)
        lab = s[["day", "minute", "F", "atm_iv", "em_exp", "sess_left", "expiry_day", "after_gap"]].copy()
        lab["dex_call_lots"] = s.dex_c / L.LOT
        lab["dex_put_lots"] = s.dex_p / L.LOT
        lab["gex_tot_lots_pt"] = s.gex_tot / L.LOT
        lab["gex_1pct_cr"] = s.gex_tot * s.F ** 2 / 100 / 1e7
        lab["gex_cp_lots_pt"] = s.gex_cp / L.LOT
        lab["cp_share"] = s.cp_share
        lab["charm_tot_lots_h"] = s.charm_tot / L.LOT
        lab["charm_cp_lots_h"] = s.charm_cp / L.LOT
        lab["vanna_tot_lots_volpt"] = s.vanna_tot / L.LOT
        lab["x_peak"] = s.F - s.peak_dist
        lab["peak_ratio"] = s.peak_ratio
        lab["x_flip"] = s.F - s.flip_dist
        lab["z_flip"] = s.zf
        lab["clock"] = s.clock
        lab["kstar"] = s.kstar
        lab["wstar_share"] = s.wstar_share
        lab["c1_share"] = s.gex_C1 / s.gex_tot
        lab["c2_share"] = s.gex_C2 / s.gex_tot
        lab["raw_state"] = s.raw
        lab["regime"] = s.regime
        lab.to_parquet(L.HERE + "/labels.parquet", index=False)
        print("labels.parquet", lab.shape, lab.day.nunique(), "days")
