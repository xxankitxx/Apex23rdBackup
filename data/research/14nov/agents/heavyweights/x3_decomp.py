"""heavyweights / x3_decomp: is hw_lead1's link to the next minutes the basket or just the future's own 1-minute reversal?
Forward moves in points by decile, and a two-input regression (found split, analysis only)."""
import os
import numpy as np, pandas as pd

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
G = G[G.typ == "N"].copy()
for f in ("hw_lead1", "f_mom1", "hw_mv1", "hw_lead5", "cdz", "zv30", "cdiv", "zbx60", "zbx30"):
    q = pd.qcut(G[f].rank(method="first"), 10, labels=False)
    t = G.groupby(q).agg(x=(f, "mean"), f5=("y_fwd5", "mean"), f10=("y_fwd10", "mean"), f30=("y_fwd30", "mean"), ce_c=("r_CE_C", "mean"), pe_c=("r_PE_C", "mean"),
                         ce_a=("r_CE_A", "mean"), pe_a=("r_PE_A", "mean"))
    print(f); print(t.round(2).T.to_string())
# regression of fwd10 on hw_mv1 and f_mom1 (per-day demeaned)
ok = G[["hw_mv1", "f_mom1", "y_fwd10", "y_fwd5"]].notna().all(1)
g = G[ok]
for y in ("y_fwd5", "y_fwd10"):
    X = np.c_[np.ones(len(g)), g.hw_mv1, g.f_mom1]
    b, *_ = np.linalg.lstsq(X, g[y].to_numpy(), rcond=None)
    print(y, "coef const, hw_mv1, f_mom1:", np.round(b, 3))
# per-day sign of each coefficient
co = []
for d, x in g.groupby("day"):
    X = np.c_[np.ones(len(x)), x.hw_mv1, x.f_mom1]
    b, *_ = np.linalg.lstsq(X, x.y_fwd10.to_numpy(), rcond=None)
    co.append(b)
co = np.array(co)
print("days with hw_mv1 coef > 0:", (co[:, 1] > 0).mean().round(2), "f_mom1 coef < 0:", (co[:, 2] < 0).mean().round(2), "median", np.median(co, 0).round(3))
print("std of fwd10", g.y_fwd10.std().round(1), "em median", G.em.median())
