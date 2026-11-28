"""exploration only (no P&L): IV-dynamics features vs forward future move and forward ATM IV change, found split."""
import os, sys, glob
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
FE = r"D:\ApexOptions\data\research\hist_wx\feat"
rows = []
for p in sorted(glob.glob(os.path.join(FE, "2*.parquet"))):
    d = os.path.basename(p)[:10]
    if not ("2026-05-07" <= d <= "2026-10-16"):
        continue
    M = pd.read_parquet(p)
    M = M[[c for c in M.columns if not c.startswith("y_")]].reset_index(drop=True)
    f = M.f_from_open.to_numpy()
    for h in (5, 15, 30, 60):
        M[f"fw{h}"] = pd.Series(f).shift(-h).to_numpy() - f
        M[f"iv_fw{h}"] = M.o_iv.shift(-h) - M.o_iv
    rows.append(M)
A = pd.concat(rows, ignore_index=True)
A.to_parquet("found_minutes.parquet")
print(A.shape, A.day.nunique())
print(A[["o_iv", "o_iv5", "o_iv15", "o_iv_rich", "o_skew", "c_em", "c_dte"]].describe().round(3).to_string())
