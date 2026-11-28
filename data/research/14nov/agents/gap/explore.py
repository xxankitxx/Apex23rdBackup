"""gap exploration on 1-minute futures (h4 set): spot-corrected gap, fill rates, conditional forward moves.
Eras used: 'pre' = 2022-11-15..2024-11-13 (not in any arena split) and 'found'. judged/window/holdout NOT looked at."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, lab1s
m = lab1s.meta(); ks = sorted(m)
rows = []
for j, d in enumerate(ks):
    if j == 0: continue
    D = m[d]; P = m[ks[j - 1]]
    if not D.get("em") or D.get("pc") is None: continue
    era = "pre" if d < "2024-11-14" else ("found" if "2026-05-07" <= d <= "2026-10-16" else "other")
    if era == "other": continue
    b, bp = D["basis"], P["basis"]
    o, h, l, c = (np.asarray(D[k], float) - b for k in "ohlc")
    pcs = P["c"][-1] - bp; phs = P["h"].max() - bp; pls = P["l"].min() - bp
    em = D["em"]; g = o[0] - pcs; graw = D["o"][0] - D["pc"]
    r = dict(day=d, era=era, dte=D["dte"], em=em, g=g / em, graw=graw / em, roll=D["expiry"] != P["expiry"],
             prng=(phs - pls) / em, out=(1 if o[0] > phs else (-1 if o[0] < pls else 0)))
    s = np.sign(g) if g != 0 else 1.0
    for k in (1, 5, 10, 15, 30):
        r[f"m{k}"] = s * (c[k - 1] - o[0]) / em            # move since the open, in the gap's direction
    # filled by end of day / by minute 60
    for t in (15, 30, 60, 375):
        r[f"fill{t}"] = bool((l[:t].min() <= pcs) if g > 0 else (h[:t].max() >= pcs))
    # forward from minute k close: move by k+60, k+120, close; MFE/MAE within 120 min in the gap direction
    for k in (5, 15, 30):
        e = c[k - 1]
        r[f"f{k}_60"] = s * (c[min(k + 59, 374)] - e) / em
        r[f"f{k}_120"] = s * (c[min(k + 119, 374)] - e) / em
        r[f"f{k}_eod"] = s * (c[-1] - e) / em
        hh, ll = h[k:k + 120].max(), l[k:k + 120].min()
        r[f"up{k}"] = ((hh - e) if s > 0 else (e - ll)) / em
        r[f"dn{k}"] = ((e - ll) if s > 0 else (hh - e)) / em
    rows.append(r)
T = pd.DataFrame(rows)
T.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\gap\gapstats.parquet")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(T.groupby(["era", "roll"])[["g", "graw"]].agg(["mean", "std", "count"]).round(3))
T["ag"] = T.g.abs()
T["gb"] = pd.cut(T.ag, [0, 0.1, 0.2, 0.3, 0.5, 0.8, 5])
for era in ("pre", "found"):
    x = T[T.era == era]
    print("\n==", era, len(x))
    print(x.groupby("gb")[["fill15", "fill30", "fill60", "fill375", "m5", "m15", "f5_60", "f5_120", "f15_120", "f15_eod", "f30_eod"]].mean().round(3).assign(n=x.groupby("gb").size()))
