import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\gap")
import pandas as pd
import scan, rules as R
grid = {}
for z in (0.2, 0.3):
    for lm in (0.3, 0.4):
        for k in (5, 15):
            grid[f"revgap go z{z} loc<={lm} k{k}"] = R.revgap(z, lm, k)
for k in (5, 15):
    grid[f"contgap fade z0.2 loc>=0.7 k{k}"] = R.revgap(0.2, 9, k, mode="fade", lmin=0.7)
    grid[f"contgap go z0.2 loc>=0.7 k{k}"] = R.revgap(0.2, 9, k, mode="go", lmin=0.7)
rows = []
for name, rule in grid.items():
    for var in ("def", "long", "short"):
        rows.append(scan.score(rule, name, var, show=False))
A = pd.concat(rows, ignore_index=True)
A.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\gap\scan2.parquet")
scan.arena.record("gap", "scan2-revgap", A.assign(split="found"), f"event-library: reversal/continuation gap by prior-close location: {len(grid)} rules x 3 exits = {len(grid)*3}")
cols = ["name", "var", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "pooled_gain"]
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
for typ in ("normal", "expiry"):
    print("=====", typ); print(A[A.typ == typ][cols].to_string(index=False))
