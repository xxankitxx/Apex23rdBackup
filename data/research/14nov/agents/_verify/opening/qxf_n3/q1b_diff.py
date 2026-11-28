"""Diff the agent's saved found trades vs the skeptic re-run."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\opening\tr_found_qxf_k60_r0.9_n3.parquet")
B = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\_verify\opening\qxf_n3\tr_repro.parquet")
B = B[B.split == "found"]
print("agent", len(A), round(A.ret.mean(), 2), "mine", len(B), round(B.ret.mean(), 2))
print(A.columns.tolist())
m = A.merge(B, on=["day", "i_in", "side"], how="outer", suffixes=("_a", "_b"), indicator=True)
print(m._merge.value_counts())
m["d"] = m.ret_a - m.ret_b
x = m[(m._merge != "both") | (m.d.abs() > 0.01)]
cols = [c for c in ["day", "i_in", "side", "ret_a", "ret_b", "i_out_a", "i_out_b", "why_a", "why_b", "price_a", "price_b", "K_a", "K_b"] if c in m]
print(x[cols].to_string())
print("mtime agent file", pd.Timestamp(os.path.getmtime(r"D:\ApexOptions\data\research\14nov\agents\opening\tr_found_qxf_k60_r0.9_n3.parquet"), unit="s"))
