"""stats of v6 nulls per split / day type (5 seeds).   py -3.13 v7_nullstats.py"""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
HERE = os.path.dirname(os.path.abspath(__file__))
def dlist(sp, typ):
    out = []
    for d in arena.sessions(sp):
        if d not in lab1s.meta() or not (d in arena.REC or os.path.exists(arena._fut_path(d))):
            continue
        e = arena.is_expiry(d)
        if (typ == "normal" and e) or (typ == "expiry" and (not e or not arena.has_wx(d))) or (typ == "both" and e and not arena.has_wx(d)):
            continue
        out.append(d)
    return out
res = {}
for kind in ("post", "coin"):
    T = pd.read_parquet(os.path.join(HERE, f"v6_{kind}.parquet"))
    for sp in ("found", "judged", "window"):
        for ty in ("normal", "expiry", "both"):
            dd = dlist(sp, ty); rows = []
            for s, g in T[T.split == sp].groupby("seed"):
                x = arena.stats(g, dd); rows.append((s, x.get("trades", 0), x.get("per_trade"), x.get("day_sum", 0)))
            R = pd.DataFrame(rows, columns=["seed", "trades", "per_trade", "day_sum"])
            res[f"{kind} {sp}/{ty}"] = dict(trades=float(R.trades.mean()), per_trade_mean=round(float(R.per_trade.mean()), 2),
                day_sum_mean=round(float(R.day_sum.mean()), 1), day_sum_sd=round(float(R.day_sum.std(ddof=1)), 1),
                day_sum_max=round(float(R.day_sum.max()), 1), seeds=R.values.round(2).tolist())
            print(kind, sp, ty, {k: v for k, v in res[f"{kind} {sp}/{ty}"].items()})
json.dump(res, open(os.path.join(HERE, "v7_nullstats.json"), "w"), indent=1)
