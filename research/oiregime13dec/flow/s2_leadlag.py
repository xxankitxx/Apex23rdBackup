"""13 Dec, flow step 2b: does the money ladder lead the index? Lead-lag per day, averaged over days, with a
same-clock other-day placebo.   py -3.13 research/oiregime13dec/flow/s2_leadlag.py [disc|held|all]

Series (one-minute rupees unless said):
  otm_buy  = LO_c(o13+o4p) - LO_p(o13+o4p)      aggressive OTM buying with OI rising, calls minus puts (+ = bullish demand)
  wr_lean  = WR_p(atm+o13) - WR_c(atm+o13)      aggressive writing with OI rising, puts minus calls (+ = writers lean under)
  sc_dir   = SC_c(all) - SC_p(all)              buyer-initiated covering, calls minus puts
  sflow    = dflow_c + dflow_p                  all signed option delta flow (rupees per point)
  wr_share = (WR_c+WR_p over atm+o13, trailing 15) / (turnover of the same strikes, trailing 15)      for stalls
  both_wr  = min(WR_c, WR_p over atm+o13, trailing 15) / turnover                                    for stalls
r[m] = F[m] - F[m-1].  corr_k = per-day correlation of x[m] with r[m+k]; k >= 1 means the flow came first.
A flow credited to minute m can hold trades from minute m-1 (the OI tick is up to 60 s late), so k = 0 and k = -1
are both 'same time'. Placebo: x from the next day of the same kind (expiry/normal) at the same clock minute.
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import flowlib as L

which = sys.argv[1] if len(sys.argv) > 1 else "disc"
df = pd.read_parquet(os.path.join(L.OUT, "feat.parquet"))
df["otm_buy"] = df.LO_c_o13 + df.LO_c_o4p - df.LO_p_o13 - df.LO_p_o4p
df["wr_lean"] = df.WR_p_atm + df.WR_p_o13 - df.WR_c_atm - df.WR_c_o13
df["sc_dir"] = sum(df[f"SC_c_{b}"] for b in ("itm", "atm", "o13", "o4p")) - sum(df[f"SC_p_{b}"] for b in ("itm", "atm", "o13", "o4p"))
df["sflow"] = df.dflow_c + df.dflow_p
df["r"] = df.groupby("day").F.diff()
SER = ["otm_buy", "wr_lean", "sc_dir", "sflow", "fflow", "r"]
KS = list(range(-5, 11))
days = dict(disc=L.DISC, held=L.HELD, all=L.DAYS)[which]
G = {d: g.reset_index(drop=True) for d, g in df.groupby("day")}
def partner(d):
    same = [x for x in L.DAYS if G[x].expiry_day.iloc[0] == G[d].expiry_day.iloc[0]]
    return same[(same.index(d) + 1) % len(same)]

def cc(x, y, ok):
    ok = ok & np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 50 or x[ok].std() == 0 or y[ok].std() == 0:
        return np.nan
    return np.corrcoef(x[ok], y[ok])[0, 1]

def summ(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    k, n, p = L.sign_test(v)
    return f"{v.mean():+.4f} (se {v.std(ddof=1) / np.sqrt(len(v)):.4f}, {k}/{n} days +, p={p:.3f})"

for kind, sel in (("normal", False), ("expiry", True)):
    dd = [d for d in days if G[d].expiry_day.iloc[0] == sel]
    print(f"\n=== {which}: {kind} days, n = {len(dd)} ===")
    for s in SER:
        res = {k: [] for k in KS}; pl = {k: [] for k in KS}
        pred = {h: [] for h in (5, 15, 30, 60)}; ppred = {h: [] for h in (5, 15, 30, 60)}
        for d in dd:
            g, q = G[d], G[partner(d)]
            ok = (~g.after_gap.values) & (g.minute.values >= 3)
            x, xp, r = g[s].values, q[s].values, g.r.values
            for k in KS:
                rk = np.roll(r, -k); okk = ok.copy()
                if k > 0: okk[-k:] = False
                if k < 0: okk[:-k] = False
                res[k].append(cc(x, rk, okk)); pl[k].append(cc(xp, rk, okk & ~q.after_gap.values))
            x5, xp5 = L.trail(np.where(ok, x, 0), 5), L.trail(np.where(~q.after_gap.values, xp, 0), 5)
            for h in pred:
                pred[h].append(cc(x5, g[f"move_{h}"].values, ok)); ppred[h].append(cc(xp5, g[f"move_{h}"].values, ok))
        print(f"-- {s}")
        print("   k:      " + " ".join(f"{k:+6d}" for k in KS))
        print("   corr:   " + " ".join(f"{np.nanmean(res[k]):+6.3f}" for k in KS))
        print("   t(day): " + " ".join(f"{np.nanmean(res[k]) / (np.nanstd(res[k], ddof=1) / np.sqrt(len(dd))):+6.1f}" for k in KS))
        print("   placebo:" + " ".join(f"{np.nanmean(pl[k]):+6.3f}" for k in KS))
        for h in pred:
            print(f"   trailing-5 sum vs move_{h}: {summ(pred[h])}   placebo {summ(ppred[h])}")
    # stalls
    print("-- writers leaning before stalls (trailing 15 min, atm+o13): per-day Spearman with the next 30 minutes")
    for nm in ("wr_share", "both_wr", "open_share"):
        out = {k: [] for k in ("range_30", "eff_30", "range_30|past", "eff_30|past", "pl_range_30", "pl_eff_30")}
        for d in dd:
            g, q = G[d], G[partner(d)]
            def feat(g):
                okg = (~g.after_gap.values) & (g.minute.values >= 3)
                wc = L.trail(np.where(okg, g.WR_c_atm + g.WR_c_o13, 0), 15); wp = L.trail(np.where(okg, g.WR_p_atm + g.WR_p_o13, 0), 15)
                lo = L.trail(np.where(okg, g.LO_c_atm + g.LO_c_o13 + g.LO_p_atm + g.LO_p_o13, 0), 15)
                v = L.trail(np.where(okg, g.V_c_atm + g.V_c_o13 + g.V_p_atm + g.V_p_o13, 0), 15)
                v = np.where(v > 0, v, np.nan)
                return dict(wr_share=(wc + wp) / v, both_wr=np.minimum(wc, wp) / v, open_share=(wc + wp + lo) / v)[nm]
            x, xp = feat(g), feat(q)
            F = g.F.values
            past = pd.Series(F).rolling(16).apply(lambda w: w.max() - w.min(), raw=True).values
            ok = (g.minute.values >= 20) & (g.minute.values <= 345) & np.isfinite(x) & np.isfinite(past) & ~g.after_gap.values
            for y in ("range_30", "eff_30"):
                yy = g[y].values
                o2 = ok & np.isfinite(yy)
                if o2.sum() < 80: continue
                out[y].append(spearmanr(x[o2], yy[o2])[0])
                # partial on the past 15-minute range: rank-residualise both
                rx, ry, rp = rankdata(x[o2]), rankdata(yy[o2]), rankdata(past[o2])
                ex = rx - np.polyval(np.polyfit(rp, rx, 1), rp); ey = ry - np.polyval(np.polyfit(rp, ry, 1), rp)
                out[y + "|past"].append(np.corrcoef(ex, ey)[0, 1])
                o3 = o2 & np.isfinite(xp)
                if o3.sum() > 80: out["pl_" + y].append(spearmanr(xp[o3], yy[o3])[0])
        print(f"   {nm}: " + " | ".join(f"{k} {summ(v)}" for k, v in out.items()))
