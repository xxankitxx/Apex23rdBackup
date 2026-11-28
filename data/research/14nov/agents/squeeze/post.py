import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, arena
A = pd.read_parquet("trades_xfade_found.parquet"); B = pd.read_parquet("trades_xfade_judged_window.parquet")
T = pd.concat([A, B], ignore_index=True)
C = arena.champion_trades()
def dsum(x): return x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1))
print(T.groupby(["split", "price"]).ret.agg(["count", "mean", lambda r: (r > 0).mean() * 100]).round(2))
T["mon"] = T.day.str[:7]
print(T.groupby("mon").agg(n=("ret", "size"), mean=("ret", "mean"), days=("day", "nunique")).round(2).T.to_string())
dd = dsum(T); dc = dsum(C[C.day.isin(T.day.unique()) | C.day.isin(dd.index)])
allD = sorted(set(arena.sessions("found")) | set(arena.sessions("judged")) | set(arena.sessions("window")))
nd = [d for d in allD if not arena.is_expiry(d)]
x = dd.reindex(nd).fillna(0); y = dsum(C).reindex(nd).fillna(0)
for sp in ("found", "judged", "window"):
    dds = [d for d in arena.sessions(sp) if d in x.index]
    print(sp, "corr(fade day, champion day) =", round(np.corrcoef(x[dds], y[dds])[0, 1], 2))
print(T.groupby("why").ret.agg(["count", "mean"]).round(2))
print(T.groupby(["split"]).hold_s.median())
