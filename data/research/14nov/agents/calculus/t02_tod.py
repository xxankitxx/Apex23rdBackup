import sys, glob, os; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import pandas as pd, numpy as np, scan
for k in ["ref_fade20_z06_def","ref_fade20_z04_fx","brake_z03_w300_fx","turn_z03_w300_fx","spring_x02_fx","ke15_fade_fx","ke15_follow_def","ignite_v2_a1_def","agree_v15_def"]:
    T = pd.read_parquet(f"trades/s01__{k}.parquet")
    T = T[T.dte > 0] if False else T
    for typ, Tt in (("norm", T[T.dte > 0]), ("exp", T[T.dte == 0])):
        tb = scan.tod_table(Tt)
        print("==", k, typ, "why:", Tt.why.value_counts().to_dict())
        print(tb.T.to_string())
