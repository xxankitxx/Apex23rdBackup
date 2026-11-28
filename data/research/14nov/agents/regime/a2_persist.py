"""A2: do day regimes persist? (pre + found only)"""
import numpy as np, pandas as pd
S = pd.read_parquet("daystats.parquet").sort_values("day").reset_index(drop=True)
def sp(d):
    if d < "2024-11-14": return "pre"
    if "2026-05-07" <= d <= "2026-10-16": return "found"
    return "other"
S["sp"] = S.day.map(sp)
for c in ["vr5", "vr15", "er", "ac5", "b20", "b60", "fol", "rng"]:
    S[c + "_l1"] = S[c].shift(1)
    S[c + "_m5"] = S[c].shift(1).rolling(5).mean()
    S[c + "_m10"] = S[c].shift(1).rolling(10).mean()
    S[c + "_m20"] = S[c].shift(1).rolling(20).mean()
T = S[S.sp.isin(["pre", "found"])]
print(T.groupby("sp")[["vr5", "vr15", "er", "ac5", "b20", "b60", "fol", "rng"]].mean().round(3))
print("\ncorr of today's b20 / fol with trailing inputs")
for tgt in ["b20", "b60", "fol", "vr15"]:
    out = {}
    for c in ["vr5", "vr15", "er", "ac5", "b20", "b60", "fol", "rng"]:
        for s in ["_l1", "_m5", "_m10", "_m20"]:
            out[c + s] = [round(g[tgt].corr(g[c + s]), 3) for _, g in T.groupby("sp")]
    print(tgt, pd.DataFrame(out, index=["found", "pre"]).T.to_string())
# found period month by month
T2 = S.copy(); T2["mo"] = T2.day.str[:7]
print(T2.groupby("mo")[["vr15", "b20", "fol", "er", "rng"]].mean().round(3).tail(30).to_string())
