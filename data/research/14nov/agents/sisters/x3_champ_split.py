"""sisters / x3 (found only, no new trades): the champion's own trades split by what banknifty did over the 20 minutes
before the entry (in its own sigma units vs nifty's), read at the last closed minute before the entry."""
import os, sys, glob
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import numpy as np, pandas as pd
import scr, gen_lib as G

C = pd.read_parquet("D:/ApexOptions/data/research/14nov/agents/_champion_trades.parquet")
C = C[(C.day >= "2026-05-07") & (C.day <= "2026-10-16")]
FE = r"D:\ApexOptions\data\research\hist_wx\feat"
out = []
for d, g in C.groupby("day"):
    p = os.path.join(FE, f"{d}.parquet")
    if not os.path.exists(p):
        continue
    M = pd.read_parquet(p); M = M[[c for c in M.columns if not c.startswith("y_")]]
    F = G.zfeats(scr.feats(M))
    for r in g.itertuples():
        m = (r.i_in - 1 - 59) // 60          # last minute closed at or before the decision second
        row = F[F.minute == m]
        if not len(row):
            continue
        row = row.iloc[0]
        sg = 1 if r.side == "CE" else -1
        zn, zb = row.zn20, row.zb20
        along = (abs(zb) >= 0.6 * abs(zn)) and (np.sign(zb) == np.sign(zn))
        out.append(dict(day=d, dte=r.dte, ret=r.ret, side=r.side, along=along, corr=row.corr30, zn=zn, zb=zb, sgzb=sg * zb))
X = pd.DataFrame(out)
X["exp"] = X.dte == 0
print(X.groupby(["exp", "along"]).ret.agg(["count", "mean", "sum", lambda s: (s > 0).mean() * 100]).round(2))
X["cq"] = pd.qcut(X["corr"], 3, labels=["lo", "mid", "hi"])
print(X.groupby(["exp", "cq"]).ret.agg(["count", "mean", "sum"]).round(2))
X["bq"] = pd.qcut(X["sgzb"], 3, labels=["bn_against", "bn_flat", "bn_with"])
print(X.groupby(["exp", "bq"]).ret.agg(["count", "mean", "sum"]).round(2))
