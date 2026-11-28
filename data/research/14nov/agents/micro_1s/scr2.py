"""micro_1s screen 2 (found only): the volatility-burst fade (temporary price impact reverts) and the push-count fade."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim, arena
T = sim.grid()
REC = "--rec" in sys.argv
rows = []


def go(name, ce, pe, lad="def", gap=900, level=False):
    Tr = sim.run(T, ce, pe, lad=lad, gap=gap, level=level)
    R = sim.score(T, Tr, name=f"{name}|{lad}", show=False)
    if REC:
        arena.record("micro_1s", f"{name}|{lad}", R, "scr2 grid screen (found, minute grid, ml_gbm labels)")
    for r in R.to_dict("records"):
        if r["trades"]:
            rows.append(r)


c = T
with np.errstate(invalid="ignore"):
    for r in (1.5, 1.8, 2.1):
        for L in (30, 60, 120):
            for zmin in (0.0, 0.5):
                for gap in (300, 900):
                    for lad in ("short", "def"):
                        z = c[f"zl{L}"]
                        b = c.rvr >= r
                        go(f"E2_rvfade_r{r}_L{L}_z{zmin}_g{gap}", b & (z < -zmin), b & (z > zmin), lad, gap)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "scr2.csv"), index=False)
cols = ["idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "h1", "h2", "pooled_gain"]
with pd.option_context("display.width", 250):
    print(R[R.days == "normal"].sort_values("day_sum", ascending=False)[cols].to_string(index=False))
    print(R[R.days == "expiry"].sort_values("day_sum", ascending=False)[cols].head(15).to_string(index=False))
print("variants", len(R[R.days == "normal"]))
