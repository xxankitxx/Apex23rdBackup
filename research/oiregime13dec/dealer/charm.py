"""13 Dec, dealer angle, step 5: charm (delta decay with the clock) against the futures tape, afternoons.

    py -3.13 research/oiregime13dec/dealer/charm.py disc | all

charm_tot = sum_K (OI_call+OI_put)_K * phi(d1) d2 / (2T) / 8760     units of delta per hour, the HOLDERS' side
            (> 0: the aggregate long-option delta drifts up with no price move; strikes below F weigh more)
charm_cp  = the same with (OI_call - OI_put).
If hedgers are long all the OI (convention A) they must SELL charm_tot units of futures an hour (flow = -charm_tot);
if short all of it (A') they must BUY. Under B (short calls, long puts) flow = +charm_cp; under B' flow = -charm_cp.
Tests (12:30 onward, minute 195..):
 minute level: next-30 and next-60 minute signed futures volume (fut_buy - fut_sell, units) and move of F, on the
   charm at the minute; slope and correlation, bootstrap over days; with the day's return so far as price-only control.
 day level: bleed = sum_K OI_tot [delta(F_1330, T_close) - delta(F_1330, T_1330)]: the delta that decays between 13:30
   and the close if F stands still, against the signed futures volume and the move of F from 13:30 to 15:30 (Spearman).
"""
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import lib as L


def bleed(day, m0=255):
    p = L.panel(day)
    K = p["K"].astype(float)
    F, T = p["agg_F"][m0], p["agg_T_years"]
    s = p["iv"][m0]
    o = np.nan_to_num(p["oi"][m0])
    d0 = L.greeks(F, K, T[m0], s)[0]
    d1 = L.greeks(F, K, T[-1], s)[0]
    dd = np.nan_to_num(d1 - d0)
    return (o.sum(1) * dd).sum(), ((o[:, 0] - o[:, 1]) * dd).sum()


def fwd_sum(v, h):
    v = np.nan_to_num(np.asarray(v, float))
    c = np.concatenate([[0], np.cumsum(v)])
    out = np.full(len(v), np.nan)
    out[:len(v) - h] = c[h + 1:] - c[1:len(c) - h]            # sum over minutes m+1..m+h
    return out


def slope_corr(d, x, y, ctrl=None):
    q = d[np.isfinite(d[x]) & np.isfinite(d[y])]
    X = [np.ones(len(q)), q[x].values] + ([q[ctrl].values] if ctrl else [])
    X = np.column_stack(X)
    b = np.linalg.lstsq(X, q[y].values, rcond=None)[0]
    return b[1], np.corrcoef(q[x], q[y])[0, 1]


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "disc"
    s = pd.read_parquet(L.HERE + "/state.parquet")
    s["net"] = s.fut_buy - s.fut_sell
    for h in (30, 60):
        s[f"flow_{h}"] = s.groupby("day").net.transform(lambda v: fwd_sum(v.values, h))
    s["gapf"] = s.groupby("day").after_gap.transform(lambda a: a[::-1].rolling(61, min_periods=1).max()[::-1])
    s["ret_sofar"] = s.F - s.groupby("day").F.transform("first")
    a = s[(s.minute >= 195) & (s.minute % 15 == 0) & (s.gapf == 0)].copy()
    rows = []
    for nm, d in (("disc", a[a.day <= L.DISCOVERY_LAST]), ("held", a[a.day > L.DISCOVERY_LAST])):
        if nm == "held" and which != "all":
            continue
        for sub, dd in (("normal", d[~d.expiry_day]), ("expiry", d[d.expiry_day])):
            for x in ("charm_tot", "charm_cp"):
                for y in ("flow_30", "move_30", "flow_60", "move_60"):
                    h = int(y[-2:])
                    q = dd.assign(xp=dd[x] * h / 60.0)        # predicted delta drift over the window, units
                    sl, lo, hi = L.boot_days(q, lambda t: slope_corr(t, "xp", y)[0], n=800)
                    cr, clo, chi = L.boot_days(q, lambda t: slope_corr(t, "xp", y)[1], n=800)
                    slc = slope_corr(q, "xp", y, "ret_sofar")[0]
                    pd_ = q.groupby("day").apply(lambda g: np.sign((g.xp * g[y]).sum()))
                    k, n, pv = L.sign_test(pd_.values)
                    rows.append(dict(set=f"{nm}/{sub}", x=x, y=y, days=q.day.nunique(), n=int(np.isfinite(q[y]).sum()),
                                     slope=sl, s_lo=lo, s_hi=hi, corr=cr, c_lo=clo, c_hi=chi, slope_ctrl_ret=slc,
                                     days_same_sign=k, days_n=n, sign_p=pv))
    T = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(T.round(4).to_string(index=False))
    # day level
    D = []
    for day, g in s.groupby("day"):
        bt, bc = bleed(day)
        g = g.set_index("minute")
        D.append(dict(day=day, expiry=bool(g.expiry_day.iloc[0]), sess_left=int(g.sess_left.iloc[0]), bleed_tot_lots=bt / L.LOT,
                      bleed_cp_lots=bc / L.LOT, flow_lots=g.net.loc[256:375].sum() / L.LOT, futvol_lots=g.fut_vol.loc[256:375].sum() / L.LOT,
                      move=g.F.loc[375] - g.F.loc[255], ret_to_1330=g.F.loc[255] - g.F.loc[1],
                      charm_1330_lots_h=g.charm_tot.loc[255] / L.LOT))
    D = pd.DataFrame(D)
    D["disc"] = D.day <= L.DISCOVERY_LAST
    show = D if which == "all" else D[D.disc]
    print("\nday level, 13:30 -> 15:30 (lots of 65):")
    print(show.round(1).to_string(index=False))
    for nm, d in (("disc", D[D.disc]), ("held", D[~D.disc])):
        if nm == "held" and which != "all":
            continue
        for sub, dd in (("normal", d[~d.expiry]), ("expiry", d[d.expiry]), ("all", d)):
            for x in ("bleed_tot_lots", "bleed_cp_lots", "ret_to_1330"):
                for y in ("flow_lots", "move"):
                    r, pv = spearmanr(dd[x], dd[y]) if len(dd) >= 4 else (np.nan, np.nan)
                    same = int((np.sign(dd[x]) == np.sign(dd[y])).sum())
                    print(f"  {nm}/{sub:6s} {x:15s} vs {y:9s} n {len(dd):2d}  spearman {r:6.2f} p {pv:5.2f}   same sign {same}/{len(dd)}")
    print("\nsize: median |bleed_tot| / futures volume 13:30-15:30 =", (show.bleed_tot_lots.abs() / show.futvol_lots).median().round(2),
          "; expiry days:", (show[show.expiry].bleed_tot_lots.abs() / show[show.expiry].futvol_lots).median().round(2))
    if which == "all":
        T.to_csv(L.HERE + "/charm_test.csv", index=False)
        D.to_csv(L.HERE + "/charm_days.csv", index=False)
