"""micro_1s screen 4 (found only): more trades from the push fade - re-entry while the state holds (level mode), a
shorter gap, a 10-minute window; and the k27 trades by month and by time of day."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim, arena
T = sim.grid()
out = []


def go(name, ce, pe, lad="def", gap=900, level=False):
    Tr = sim.run(T, ce, pe, lad=lad, gap=gap, level=level)
    R = sim.score(T, Tr, name=f"{name}|{lad}", show=False)
    arena.record("micro_1s", f"{name}|{lad}", R, "scr4 grid screen (found, minute grid, ml_gbm labels)")
    out.extend([r for r in R.to_dict("records") if r["trades"] and r["days"] == "normal"])


s = T.nhl900
for k in (24, 27, 30):
    go(f"A_pushfade_W900_k{k}_level", s <= -k, s >= k, level=True)
    go(f"A_pushfade_W900_k{k}_gap300", s <= -k, s >= k, gap=300)
R = pd.DataFrame(out)
cols = ["idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "h1", "h2", "pooled_gain"]
print(R[cols].to_string(index=False))
X = pd.read_parquet(os.path.join(HERE, "trades_gen_pushfade_k27_d10_found.parquet"))
X["mon"] = X.day.str[:7]
dd = X.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1))
print("\nk27 d10 by month (day_sum, trades, winners %):")
print(pd.DataFrame({"day_sum": dd.groupby(dd.index.str[:7]).sum().round(1), "trades": X.groupby("mon").size(),
                    "win": X.groupby("mon").ret.apply(lambda r: round(100 * (r > 0).mean()))}).to_string())
X["hour"] = (9.25 + X.i_in / 3600).astype(int)
print("\nby hour of entry:"); print(X.groupby("hour").ret.agg(["size", "mean", lambda r: (r > 0).mean() * 100]).round(2).to_string())
print("\nby side:"); print(X.groupby("side").ret.agg(["size", "mean"]).round(2).to_string())
print("\nexit reasons:"); print(X.groupby("why").ret.agg(["size", "mean"]).round(2).to_string())
