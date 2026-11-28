"""s16: the quiet retest with an option-maths second item (gearing = delta x spot / premium, in the photograph), and an
exact day-level permutation test of 'near expiry' on the quiet retest trades (C(13,6) = 1716 splits)."""
import sys, json, itertools
from harness import *
import pandas as pd, numpy as np
book = "spot_dc12_t12"
V = {
    "t12 | rv<1.0 & gearing>=70": lambda w, trig, taken: w["rv_ratio"] < 1.0 and w["gearing"] >= 70,
    "t12 | rv<1.0 & gearing>=80": lambda w, trig, taken: w["rv_ratio"] < 1.0 and w["gearing"] >= 80,
    "t12 | rv<1.0 & gearing>=100": lambda w, trig, taken: w["rv_ratio"] < 1.0 and w["gearing"] >= 100,
    "t12 | rv<1.0 & dte<=3": lambda w, trig, taken: w["rv_ratio"] < 1.0 and w["dte"] <= 3,
    "t12 | rv<0.9 & gearing>=70": lambda w, trig, taken: w["rv_ratio"] < 0.9 and w["gearing"] >= 70,
    "t12 | gearing>=70 (no rv)": lambda w, trig, taken: w["gearing"] >= 70,
    "t12 | rv<1.0 & gearing<70": lambda w, trig, taken: w["rv_ratio"] < 1.0 and w["gearing"] < 70,
}
out = {}
for name, f in V.items():
    row, r = run([book], {book: f})
    print(fmt(name, row)[:330])
    print("     diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in row["by_day_diff"].items()))
    print(f"     account: winners {row['W']} losers {row['L']} win rate {row['W'] / row['trades']:.3f}; added win rate {row['add_W'] / max(row['add_n'], 1):.2f}")
    out[name] = row
json.dump(out, open("s16_quiet_gearing.json", "w"), indent=1)

df = lab.trades()
g = df[(df.book == book) & (df.w_rv_ratio < 1.0)].copy()
g["pts"] = g.exit - g.entry
ds = g.groupby("day").agg(sum_pct=("ret_pct", "sum"), sum_pts=("pts", "sum"), n=("ret_pct", "size"), mean_pts=("pts", "mean"))
near = ["2026-10-19", "2026-10-26", "2026-10-27", "2026-11-03", "2026-11-06", "2026-11-09", "2026-11-16"]
print("\nquiet retest trades, day sums:"); print(ds.round(1).T.to_string())
for col in ("sum_pct", "sum_pts", "mean_pts"):
    v = ds[col].to_dict()
    days = sorted(v)
    obs = np.mean([v[d] for d in near]) - np.mean([v[d] for d in days if d not in near])
    cnt = tot = 0
    for comb in itertools.combinations(days, 7):
        s = set(comb)
        x = np.mean([v[d] for d in comb]) - np.mean([v[d] for d in days if d not in s])
        tot += 1; cnt += x >= obs - 1e-12
    print(f"  near-expiry minus other, {col}: observed {obs:+.2f}; exact one-sided permutation p {cnt / tot:.4f} ({cnt} of {tot})")
