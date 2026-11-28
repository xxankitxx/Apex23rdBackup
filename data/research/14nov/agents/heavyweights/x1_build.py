"""heavyweights / x1_build: one table per found-split minute: the captured M inputs, derived heavyweight features
(rows <= m only), the outcomes of a CE / PE bought there (sisters/tab_found.parquet: arena's own exit_ladder, ladders
A = harness default, B, C shorter) and, for ANALYSIS ONLY (never as an input), the forward index move.
    py -3.13 x1_build.py
"""
import os, sys
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np, pandas as pd
import hwlib

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
FE = r"D:\ApexOptions\data\research\hist_wx\feat"
TAB = r"D:\ApexOptions\data\research\14nov\agents\sisters\tab_found.parquet"

if __name__ == "__main__":
    T = pd.read_parquet(TAB)
    W = T.pivot_table(index=["day", "minute"], columns=["side", "lad"], values="ret")
    W.columns = [f"r_{s}_{l}" for s, l in W.columns]
    W = W.reset_index()
    typ = T.groupby("day").typ.first()
    out = []
    for d in sorted(T.day.unique()):
        M = pd.read_parquet(os.path.join(FE, f"{d}.parquet"))
        M = M[[c for c in M.columns if not c.startswith("y_")]].reset_index(drop=True)
        g = hwlib.feats(M)
        p = g.f_from_open.to_numpy()
        for k in (5, 10, 20, 30, 60):
            fw = np.full(len(p), np.nan); fw[:-k] = p[k:] - p[:-k]
            g[f"y_fwd{k}"] = fw                            # label only
        g["typ"] = typ[d]
        out.append(g)
    G = pd.concat(out, ignore_index=True).merge(W, on=["day", "minute"], how="left")
    G.to_parquet(os.path.join(HERE, "x1_found.parquet"))
    print(G.shape, G.day.nunique())
