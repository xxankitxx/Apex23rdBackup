import sys, numpy as np, pandas as pd
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
pd.set_option("display.width", 250)
A = pd.concat([pd.read_parquet(f"{OUT}/tr_found_orb_late_30_60.parquet"), pd.read_parquet(f"{OUT}/tr_final_orb_late.parquet")], ignore_index=True)
A["mon"] = A.day.str[:7]
dd = A.groupby(["split", "day"]).ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1)).reset_index()
print(A.groupby(["split", "mon"]).ret.agg(["size", "mean"]).round(2).to_string())
for sp, g in dd.groupby("split"):
    s = g.ret.sort_values(ascending=False)
    print(sp, "days traded", len(s), "top5", s.head(5).round(1).tolist(), "sum", round(s.sum(), 1), "without top5", round(s.iloc[5:].sum(), 1), "median day", round(s.median(), 2))
print(A.groupby(["split", "tag"]).ret.agg(["size", "mean", lambda r: (r > 0).mean()]).round(2).to_string())
print(A.groupby(["split", "side"]).ret.agg(["size", "mean"]).round(2).to_string())
print(A.groupby(["split", "why"]).ret.agg(["size", "mean"]).round(2).to_string())
print(A.groupby(["split", "price"]).ret.agg(["size", "mean"]).round(2).to_string())
print(A.groupby(["split", "dte"]).ret.agg(["size", "mean"]).round(2).to_string())
A["hb"] = pd.cut(A.minute, [0, 75, 90, 120, 150, 260])
print(A.groupby(["split", "hb"]).ret.agg(["size", "mean"]).round(2).to_string())
# qxf on judged by month for contrast
Q = pd.read_parquet(f"{OUT}/tr_final_qxf.parquet"); Q["mon"] = Q.day.str[:7]
print("qxf judged/window by month"); print(Q.groupby(["split", "mon"]).ret.agg(["size", "mean"]).round(2).to_string())
