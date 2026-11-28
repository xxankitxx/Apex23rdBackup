import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, numpy as np
B = pd.read_parquet("tp20_T_base.parquet")
B["ex"] = np.where(B.dte == 0, "expiry", "normal")
print(B.groupby(["split", "ex", "price"]).ret.agg(["count", "mean", "sum"]).round(2))
for s in (7, 19, 31, 43, 59):
    N = pd.read_parquet(f"tp20_T_null_tag_{s}.parquet"); N["ex"] = np.where(N.dte == 0, "expiry", "normal")
    print(s, N.groupby(["split", "ex", "price"]).ret.mean().round(2).to_dict())
o = B[(B.tag == "orb")]
print(o.groupby(["split", "ex"]).minute.describe())
print(B.groupby(["split","ex","side"]).ret.agg(["count","mean"]).round(2))
