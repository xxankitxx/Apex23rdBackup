import os, numpy as np, pandas as pd
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
T = pd.read_parquet(os.path.join(OUT, "x3_follow.parquet"))
X2 = pd.read_parquet(os.path.join(OUT, "x2_dayx.parquet")); X2 = X2[(X2.exitv == "base") & (X2.k >= 30)].assign(typ="normal", rule="fade")
A = pd.concat([T, X2[T.columns.intersection(X2.columns)]], ignore_index=True)
pd.set_option("display.width", 250)
def cell(s):
    return f"{s.ret.mean():+.2f} ({len(s)}, t {s.ret.mean() / (s.ret.std() / np.sqrt(len(s))):.1f})" if len(s) > 2 else "-"
for typ in ("normal", "expiry"):
    for rule in ("fade", "follow"):
        B = A[(A.typ == typ) & (A.rule == rule)]
        if not len(B): continue
        rows = []
        for lo_, hi_ in ((0, 0.6), (0.6, 0.9), (0.9, 1.2), (1.2, 1.6), (1.6, 99), (0, 0.9), (0.9, 99)):
            r = {"rng": f"{lo_}-{hi_}"}
            for k0, k1 in ((30, 60), (60, 120), (120, 240), (240, 330), (60, 330)):
                r[f"{k0}-{k1}"] = cell(B[(B.k >= k0) & (B.k < k1) & (B.rng > lo_) & (B.rng <= hi_)])
            rows.append(r)
        print(f"=== {typ} {rule}: rows = session range so far (em), cols = minute window")
        print(pd.DataFrame(rows).to_string(index=False))
