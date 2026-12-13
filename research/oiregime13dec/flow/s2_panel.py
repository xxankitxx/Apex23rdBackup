"""13 Dec, flow step 2: the money ladder. One row a day-minute: rupees of each quadrant by side and moneyness bucket,
signed delta flow, futures signed flow, the standard outcomes.  -> out/feat.parquet

    py -3.13 research/oiregime13dec/flow/s2_panel.py

Buckets, in strike steps of 50 from the at-the-money strike A = round(F/50)*50, counted OUT of the money
(call: n = (K-A)/50, put: n = (A-K)/50):  itm n<=-2 | atm -1<=n<=1 | o13 2<=n<=4 | o4p n>=5 (tape strikes only).
Column names: <quadrant>_<c|p>_<bucket> in rupees for the minute ending at the grid second;
quadrants LO long opening, WR writing, SC short covering, LL long liquidation.
dflow_c, dflow_p = sum over strikes of (B - S) x delta  (rupees per index point bought (+) or sold (-) by aggressors)
dopen = sum (LO - WR) x delta, dclose = sum (SC - LL) x delta  (the same, opening and closing part)
fflow = futures buy - sell (units = rupees per point).
"""
import numpy as np, pandas as pd, os
import flowlib as L

BK = ("itm", "atm", "o13", "o4p")
rows = []
for day in L.DAYS:
    f = L.flow(day)
    p = L.panel(day)
    K = f["K"].astype(float)
    F = f["F"]
    A = np.round(F / 50.0) * 50.0
    n_c = (K[None] - A[:, None]) / 50.0
    n = np.stack([n_c, -n_c], axis=2)                                   # steps out of the money, [M, K, side]
    bk = np.where(n <= -2, 0, np.where(n <= 1, 1, np.where(n <= 4, 2, 3)))
    bk = np.where(np.isfinite(n), bk, -1)
    d = dict(day=day, minute=np.arange(L.M), F=F, T=f["T"], expiry_day=bool(f["expiry_day"]), after_gap=f["after_gap"])
    for q in ("LO", "WR", "SC", "LL", "V"):
        x = f[q + "_r"]
        for s, sn in ((0, "c"), (1, "p")):
            for b, bn in enumerate(BK):
                d[f"{q}_{sn}_{bn}"] = np.where(bk[:, :, s] == b, x[:, :, s], 0).sum(1)
    dl = np.nan_to_num(f["delta"])
    for s, sn in ((0, "c"), (1, "p")):
        d[f"dflow_{sn}"] = ((f["B"][:, :, s] - f["S"][:, :, s]) * dl[:, :, s]).sum(1)
        d[f"dopen_{sn}"] = ((f["LO"][:, :, s] - f["WR"][:, :, s]) * dl[:, :, s]).sum(1)
        d[f"dclose_{sn}"] = ((f["SC"][:, :, s] - f["LL"][:, :, s]) * dl[:, :, s]).sum(1)
        d[f"doi_{sn}"] = f["dOI"][:, :, s].sum(1)
        d[f"B_{sn}"] = f["B"][:, :, s].sum(1)
        d[f"S_{sn}"] = f["S"][:, :, s].sum(1)
    d["fflow"] = p["agg_fut_buy"] - p["agg_fut_sell"]
    d["fvol"] = p["agg_fut_vol"]
    for c in ("cwall_K", "pwall_K", "cwall_dist", "pwall_dist", "cwall_oi", "pwall_oi", "vix", "spot", "fut", "fut_oi"):
        d[c] = p["agg_" + c]
    d.update(L.fwd_outcomes(F))
    rows.append(pd.DataFrame(d))
df = pd.concat(rows, ignore_index=True)
df["disc"] = df.day <= "2026-11-20"
df.to_parquet(os.path.join(L.OUT, "feat.parquet"))
print(df.shape)
ok = ~df.after_gap & (df.minute >= 2)
g = df[ok].groupby("expiry_day")
cols = [f"{q}_{s}_{b}" for q in ("LO", "WR", "SC", "LL") for s in "cp" for b in BK]
t = (g[cols].sum().T / g.day.nunique()) / 1e7
t.columns = ["normal cr/day", "expiry cr/day"]
print(t.round(1).to_string())
for sn in "cp":
    wr = df[[f"WR_{sn}_{b}" for b in BK]].sum(1); lo = df[[f"LO_{sn}_{b}" for b in BK]].sum(1)
    sh = (wr / (wr + lo))[ok & ((wr + lo) > 0)]
    print(sn, "writing share of opening rupees per minute: quantiles 5/25/50/75/95", np.round(sh.quantile([.05, .25, .5, .75, .95]).values, 3))
