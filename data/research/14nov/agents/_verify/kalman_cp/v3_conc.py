"""concentration: share of the idea's total day_sum (found + judged) from its 5 best trades; also null comparisons."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\kalman_cp"
T = pd.read_parquet(os.path.join(V, "tr_repro.parquet"))


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


for typs in (("normal",), ("normal", "expiry")):
    days = {sp: sum((ddays(sp, t) for t in typs), []) for sp in ("found", "judged")}
    tot = 0.0; parts = []
    for sp in ("found", "judged"):
        Tt = T[(T.split == sp) & T.day.isin(days[sp])]
        s = arena.stats(Tt, days[sp]); tot += s["day_sum"]; parts.append(Tt)
    P = pd.concat(parts)
    top = P.sort_values("ret", ascending=False).head(5)
    # removal-based: drop the 5 best trades, recompute day_sum per split
    rem = 0.0
    for sp in ("found", "judged"):
        Tt = P[(P.split == sp) & ~P.index.isin(top.index)]
        rem += arena.stats(Tt, days[sp]).get("day_sum", 0.0)
    print(typs, "trades", len(P), "day_sum found+judged", round(tot, 1), "top5 rets", top.ret.round(1).tolist(),
          "sum", round(top.ret.sum(), 1), "share% (sum)", round(100 * top.ret.sum() / tot, 1),
          "| day_sum without top5", round(rem, 1), "share% (removal)", round(100 * (tot - rem) / tot, 1))
    print(top[["day", "split", "side", "i_in", "ret", "why", "dte"]].to_string(index=False))
