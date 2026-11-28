"""plateau of the expiry call-wall-abandon CE rule, its timing; normal-day OI regime for fades (found only, sim)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
E = T.exp.to_numpy(); Z = np.zeros(len(T), bool)
for x in (0.004, 0.005, 0.006, 0.007, 0.008, 0.009, 0.010, 0.012, 0.014):
    test(f"CWab15 CE x{x}", E & (T.dcw15 <= -x), Z)
for x in (0.003, 0.004, 0.006, 0.008):
    test(f"CWab5 CE x{x}", E & (T.dcw5 <= -x), Z)
for x in (0.01, 0.02, 0.03):
    test(f"ca15 CE x{x}", E & (T.ca15 <= -x), Z)
r, Tr = test("CWab15 CE x0.008", E & (T.dcw15 <= -0.008), Z)
Tr = Tr.merge(T[["day", "minute", "cwd_z", "pcr", "x_mom900_z", "dte"]], on=["day", "minute"], how="left")
print(Tr.assign(hr=Tr.minute // 60).groupby("hr").ret.agg(["size", "mean", lambda x: (x > 0).mean()]).round(2))
print(Tr.groupby("day").ret.agg(["size", "mean", "sum"]).round(1).to_string())
print("cwd_z at fire:", Tr.cwd_z.describe().round(2).to_dict())
print("--- normal: fades by OI regime (tf60 = chain OI built over the last hour)")
N_ = ~E
mv = T.x_mom1200_z
for z in (0.4, 0.5, 0.6):
    test(f"fade20 z{z} edge", N_ & (mv <= -z), N_ & (mv >= z), edge_gap=20)
    test(f"fade20 z{z} tf60>0", N_ & (mv <= -z) & (T.tf60 > 0), N_ & (mv >= z) & (T.tf60 > 0), edge_gap=20)
    test(f"fade20 z{z} tf60<=0", N_ & (mv <= -z) & (T.tf60 <= 0), N_ & (mv >= z) & (T.tf60 <= 0), edge_gap=20)
