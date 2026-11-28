"""concentration: share of the idea's total day_sum (found + judged) from its 5 best trades (sum-of-returns share and
removal share); null summary (mean over 5 seeds) vs the idea, per split and day type; time-of-day of entries."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\regime"


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DD = {(sp, t): ddays(sp, t) for sp in ("found", "judged", "window") for t in ("normal", "expiry")}
for f in ("tr_repro.parquet", "tr_idea.parquet"):
    T = pd.read_parquet(os.path.join(V, f))
    for typs in (("normal",), ("normal", "expiry")):
        tot = 0.0; parts = []
        for sp in ("found", "judged"):
            days = sum((DD[(sp, t)] for t in typs), [])
            Tt = T[(T.split == sp) & T.day.isin(days)]
            tot += arena.stats(Tt, days)["day_sum"]; parts.append(Tt)
        P = pd.concat(parts)
        top = P.sort_values("ret", ascending=False).head(5)
        rem = 0.0
        for sp in ("found", "judged"):
            days = sum((DD[(sp, t)] for t in typs), [])
            rem += arena.stats(P[(P.split == sp) & ~P.index.isin(top.index)], days).get("day_sum", 0.0)
        print(f, typs, "trades", len(P), "day_sum f+j", round(tot, 1), "top5", top.ret.round(1).tolist(), "share% (sum)",
              round(100 * top.ret.sum() / tot, 1), "| without top5", round(rem, 1), "share% (removal)", round(100 * (tot - rem) / tot, 1))
        print(top[["day", "split", "side", "i_in", "ret", "why", "dte", "price"]].to_string(index=False))

R = pd.read_csv(os.path.join(V, "res_tests.csv"))
nul = R[R.variant.str.startswith("null_")].groupby(["split", "days_type"])[["per_trade", "day_sum"]].agg(["mean", "std", "max"])
idea = R[R.variant == "idea"].set_index(["split", "days_type"])[["per_trade", "day_sum"]]
print(pd.concat([idea, nul], axis=1).round(2).to_string())

I = pd.read_parquet(os.path.join(V, "tr_idea.parquet")); N0 = pd.read_parquet(os.path.join(V, "tr_null_11.parquet"))
bins = [0, 3600, 7200, 10800, 14400, 18000, 21000]
for nm, X in (("idea", I), ("null11", N0)):
    for sp in ("found", "judged"):
        Y = X[X.split == sp]
        g = Y.groupby(pd.cut(Y.i_in, bins)).ret.agg(["count", "mean"]).round(2)
        print(nm, sp, g.T.to_string())
