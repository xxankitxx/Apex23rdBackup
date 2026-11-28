import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import pandas as pd, numpy as np
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\ensemble\trades_G1_found_judged_window.parquet")
B = pd.read_parquet("v1_tr_idea.parquet")
print(len(A), len(B))
for sp in ("found","judged","window"):
    a = A[A.split==sp]; b = B[B.split==sp]
    da = set(a.day); db = set(b.day)
    print(sp, len(a), len(b), "days only mine:", sorted(db-da), "days only claim:", sorted(da-db))
    ga = a.groupby("day").ret.agg(["count","sum"]); gb = b.groupby("day").ret.agg(["count","sum"])
    j = ga.join(gb, lsuffix="_c", rsuffix="_m", how="outer").fillna(0)
    d = j[(j.count_c!=j.count_m) | ((j.sum_c-j.sum_m).abs()>0.01)]
    print(d.round(2).to_string())
import os
print(pd.Timestamp(os.path.getmtime(r"D:\ApexOptions\data\research\14nov\agents\ensemble\trades_G1_found_judged_window.parquet"), unit="s"))
