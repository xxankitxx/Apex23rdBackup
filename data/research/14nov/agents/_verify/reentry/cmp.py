import pandas as pd, numpy as np
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\reentry\trades_FINAL_rx20_judged_window.parquet")
B = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\_verify\reentry\trades_rx20_verify.parquet")
A = A[A.split == "judged"]; B = B[B.split == "judged"]
print(len(A), len(B)); print(A.price.value_counts(), B.price.value_counts())
m = A.merge(B, on=["day", "i_in", "side"], how="outer", suffixes=("_c", "_v"), indicator=True)
print(m._merge.value_counts())
d = m[(m._merge == "both") & ((m.ret_c - m.ret_v).abs() > 0.01)]
print(d[["day", "i_in", "side", "price_c", "price_v", "ret_c", "ret_v", "why_c", "why_v"]].to_string())
