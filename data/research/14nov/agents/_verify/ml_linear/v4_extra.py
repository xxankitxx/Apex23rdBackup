"""on the v2 pass (internally consistent pricing): concentration of the idea, idea vs nulls by pricing mode, null means."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
R = pd.read_csv(os.path.join(V, "res_tests.csv")); R = R[R.days_type == "normal"]
for k in ("nullU", "nullB"):
    g = R[R.variant.str.startswith(k)].groupby("split")[["trades", "per_trade", "day_sum", "pooled_gain"]].agg(["mean", "std", "max"]).round(2)
    print(k); print(g.to_string())
def ddays(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
days = {sp: ddays(sp) for sp in ("found", "judged", "window")}
T = pd.read_parquet(os.path.join(V, "tr_idea.parquet"))
P = T[T.split.isin(["found", "judged"])]
tot = sum(arena.stats(P[P.split == sp], days[sp])["day_sum"] for sp in ("found", "judged"))
for n in (5, 10, 20):
    top = P.sort_values("ret", ascending=False).head(n)
    rem = sum(arena.stats(P[(P.split == sp) & ~P.index.isin(top.index)], days[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
    print(f"top{n}: rets {top.ret.round(1).tolist()[:5]} sum {top.ret.sum():.1f} share(sum) {100*top.ret.sum()/tot:.1f}% | total {tot:.1f} without {rem:.1f} share(removal) {100*(tot-rem)/tot:.1f}%")
top = P.sort_values("ret", ascending=False).head(5)
print(top[["day", "split", "side", "tag", "i_in", "ret", "why", "price"]].to_string(index=False))
# idea vs null by pricing mode
rows = []
for v in ["idea", "flip", "delay30"] + [f"null{k}_{s}" for k in "UB" for s in (11, 23, 37, 41, 53)]:
    X = pd.read_parquet(os.path.join(V, f"tr_{v}.parquet"))
    X = X[X.split.isin(["found", "judged", "window"])]
    for (sp, pr), g in X.groupby(["split", "price"]):
        rows.append(dict(v=v if not v.startswith("null") else v[:5], seed=v, split=sp, price=pr, n=len(g), mean=g.ret.mean(), med=g.ret.median(), win=100 * (g.ret > 0).mean()))
Q = pd.DataFrame(rows)
print(Q.groupby(["split", "price", "v"])[["n", "mean", "med", "win"]].mean().round(2).to_string())
# median per trade (robust to the fat right tail) idea vs null
