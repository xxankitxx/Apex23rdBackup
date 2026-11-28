"""concentration: share of ml_A's total day_sum (found + judged) from its 5 best trades (sum-based and removal-based),
plus per-month day_sum and the judged split by pricing (model vs real IV)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
T = pd.read_parquet(os.path.join(V, "tr_repro.parquet"))


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


days = {sp: ddays(sp, "normal") for sp in ("found", "judged", "window")}
tot = 0.0; parts = []
for sp in ("found", "judged"):
    Tt = T[(T.split == sp) & T.day.isin(days[sp])]
    tot += arena.stats(Tt, days[sp])["day_sum"]; parts.append(Tt)
P = pd.concat(parts)
top = P.sort_values("ret", ascending=False).head(5)
rem = 0.0
for sp in ("found", "judged"):
    rem += arena.stats(P[(P.split == sp) & ~P.index.isin(top.index)], days[sp]).get("day_sum", 0.0)
print("trades", len(P), "day_sum found+judged", round(tot, 1), "top5", top.ret.round(1).tolist(), "sum", round(top.ret.sum(), 1),
      "share% (sum)", round(100 * top.ret.sum() / tot, 1), "| without top5", round(rem, 1), "share% (removal)", round(100 * (tot - rem) / tot, 1))
print(top[["day", "split", "side", "tag", "i_in", "ret", "why", "price"]].to_string(index=False))
for k in (10, 20):
    tk = P.sort_values("ret", ascending=False).head(k)
    r = sum(arena.stats(P[(P.split == sp) & ~P.index.isin(tk.index)], days[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
    print(f"without top{k}: day_sum {r:.1f}")
# by month
dd = []
for sp in ("found", "judged", "window"):
    Tt = T[(T.split == sp) & T.day.isin(days[sp])]
    g = Tt.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days[sp]).fillna(0.0)
    dd.append(g)
dd = pd.concat(dd)
print(dd.groupby(dd.index.str[:7]).agg(["sum", "count"]).round(1).to_string())
# judged by pricing
J = T[T.split == "judged"]
print(J.groupby("price").ret.agg(["count", "mean", lambda r: (r > 0).mean() * 100]).round(2).to_string())
print(T.groupby(["split", "tag"]).ret.agg(["count", "mean"]).round(2).to_string())
print(T.groupby(["split", "side"]).ret.agg(["count", "mean"]).round(2).to_string())
