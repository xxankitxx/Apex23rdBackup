import pandas as pd, numpy as np
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\opening\tr_found_orb_late_30_60.parquet")
B = pd.read_parquet("tr_repro.parquet"); B = B[B.split == "found"]
m = A.merge(B, on=["day", "i_in"], how="outer", suffixes=("_a", "_b"), indicator=True)
print(m._merge.value_counts())
d = m[(m._merge != "both") | ((m.ret_a - m.ret_b).abs() > 1e-6)]
pd.set_option("display.width", 250)
print(d[["day", "i_in", "side_a", "side_b", "ret_a", "ret_b", "price_a", "price_b", "why_a", "why_b", "_merge"]].to_string())
