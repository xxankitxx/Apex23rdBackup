import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\gap")
import pandas as pd
import scan, rules as R
grid = {}
for k in (1, 2, 3, 5, 7, 10):
    grid[f"revgap z0.2 loc<=0.4 k{k}"] = R.revgap(0.2, 0.4, k)
for z in (0.1, 0.15):
    grid[f"revgap z{z} loc<=0.4 k5"] = R.revgap(z, 0.4, 5)
grid["revgap z0.2 loc<=0.5 k5"] = R.revgap(0.2, 0.5, 5)
rows = []
for name, rule in grid.items():
    for var in ("def",):
        rows.append(scan.score(rule, name, var, show=False, types=("normal",)))
A = pd.concat(rows, ignore_index=True)
scan.arena.record("gap", "scan3-revgap-sens", A.assign(split="found"), f"event-library: revgap sensitivity, entry minute and gap/loc cut, def exits, normal days: {len(grid)}")
cols = ["name", "var", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "worst_day", "pooled_gain"]
pd.set_option("display.width", 250)
print(A[cols].to_string(index=False))
# per-trade list of the base variant
T = scan.run(R.revgap(0.2, 0.4, 5), "def")
T = T[T.day.isin(scan.DT["normal"])]
print(T[["day", "side", "k", "ret", "why"]].to_string(index=False))
