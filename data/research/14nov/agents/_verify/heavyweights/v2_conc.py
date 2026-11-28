"""concentration, entry-time mix, and a time-matched null (each idea trade moved to a random second within +-20 min
of its own entry, same side) for the same 5 seeds. Reads tr_tests.parquet; read-only outside this folder."""
import os, sys
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import s44_wxfeat
s44_wxfeat.one = lambda day: (day, "skip")
import arena, lab1s
from apex import fastlab as FL

OUT = os.path.dirname(os.path.abspath(__file__))
T = pd.read_parquet(os.path.join(OUT, "tr_tests.parquet"))
I = T[T["var"] == "idea"].copy()


def dsum(X):
    return X.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sum()


tot = dsum(I)
top = I.sort_values("ret", ascending=False).head(5)
print("total day_sum found+judged", round(tot, 1), "  per split", {s: round(dsum(I[I.split == s]), 1) for s in ("found", "judged")})
print("top5 trades:\n", top[["day", "split", "side", "minute", "ret", "why"]].to_string(index=False))
print("top5 ret sum", round(top.ret.sum(), 1), "share %", round(100 * top.ret.sum() / tot, 1))
rest = I.drop(top.index)
print("day_sum without top5", round(dsum(rest), 1), " removal share %", round(100 * (tot - dsum(rest)) / tot, 1))
dd = I.groupby(["split", "day"]).ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sort_values(ascending=False)
print("best 5 days:\n", dd.head(5).round(1).to_string())
print("per split without its best day:", {s: round(dd[s].sum() - dd[s].max(), 1) for s in ("found", "judged")})
print("median trade ret", I.groupby("split").ret.median().round(2).to_dict())
print("side mix", I.groupby(["split", "side"]).ret.agg(["count", "mean"]).round(2).to_string())
I["hr"] = (I.minute // 60)
print("entry hour (0 = 09:15)", I.groupby(["split", "hr"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
I["mon"] = I.day.str[:7]
print("per month", I.groupby("mon").ret.agg(["count", "mean", "sum"]).round(2).to_string())

# time-matched null
rows = []
for d, g in I.groupby("day"):
    D = lab1s.session(d, fwd=FL.load_day(d)["fwd"].copy()) if d in arena.REC else lab1s.session(d)
    ctx = dict(day=d, D=D, M=None)
    sp = g.split.iloc[0]
    k = len(g)
    for seed in (11, 23, 37, 41, 53):
        rng = np.random.default_rng([seed, 7, int(d.replace("-", ""))])
        best = None
        for att in range(400):
            ii = (g.i_in.to_numpy() - 1) + rng.integers(-1200, 1201, size=k)
            ii = np.clip(ii, 659, 20699)
            tr = arena.run_day(ctx, [(int(a), b, "tnull", {}) for a, b in zip(ii, g.side)])
            if len(tr) == k:
                best = tr; break
            if best is None or len(tr) > len(best):
                best = tr
        for t in best:
            rows.append(dict(t, var=f"tnull{seed}", split=sp))
N_ = pd.DataFrame(rows)
N_.to_parquet(os.path.join(OUT, "tr_tnull.parquet"))
days = {}
for sp in ("found", "judged"):
    ds = arena.sessions(sp)
    days[sp] = [d for d in ds if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
out = []
for var, g in N_.groupby("var"):
    for sp in ("found", "judged"):
        out.append(dict(var=var, split=sp, **arena.stats(g[g.split == sp], days[sp])))
S = pd.DataFrame(out)
S.to_csv(os.path.join(OUT, "res_tnull.csv"), index=False)
print(S[["var", "split", "trades", "winners", "per_trade", "day_sum", "t"]].to_string(index=False))
print("tnull mean", S.groupby("split")[["per_trade", "day_sum"]].mean().round(2).to_dict())
