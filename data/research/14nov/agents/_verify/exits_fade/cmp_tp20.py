import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, numpy as np, arena
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\exits_fade\final_fade3_tp20.parquet")
B = pd.read_parquet("tp20_T_base.parquet")
print(os.path.getmtime(r"D:\ApexOptions\data\research\14nov\agents\exits_fade\final_fade3_tp20.parquet"))
for sp in ("judged",):
    a = A[A.split == sp]; b = B[B.split == sp]
    k = ["day", "i_in", "side"]
    m = a.merge(b, on=k, how="outer", suffixes=("_a", "_b"), indicator=True)
    print(m._merge.value_counts())
    m["d"] = m.ret_b - m.ret_a
    diff = m[(m._merge != "both") | (m.d.abs() > 1e-6)]
    print(diff[["day", "i_in", "side", "dte_a", "dte_b", "tag_a", "tag_b", "price_a", "price_b", "K_a", "K_b", "ret_a", "ret_b", "why_a", "why_b"]].to_string())
    for d in sorted(set(diff.day)):
        print(d, arena.is_expiry(d), arena.has_wx(d))
