import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\gap")
import pandas as pd
import scan, rules as R
grid = {}
for z in (0.2, 0.4, 0.7):
    for k in (5, 15, 30):
        grid[f"gap z{z} k{k}"] = R.at_k(z, k, mode="gap")
        grid[f"antigap z{z} k{k}"] = R.at_k(z, k, mode="antigap")
for z in (0.2, 0.4):
    for a in (0.1, 0.2, 0.3):
        grid[f"go_dyn z{z} a{a}"] = R.go_dyn(z, a)
        grid[f"fill_dyn z{z} a{a}"] = R.fill_dyn(z, a)
for z in (0.3, 0.6):
    for a in (0.2, 0.4):
        grid[f"ext_fade z{z} a{a}"] = R.ext_fade(z, a)
for z in (0.0, 0.2, 0.4):
    for mode in ("with", "against", "fadewith", "fadeagainst"):
        grid[f"orb15 z{z} {mode}"] = R.orb(z, 15, mode)
for z in (0.3, 0.5):
    for mode in ("bounce", "break"):
        grid[f"touch z{z} {mode}"] = R.touch(z, mode)
rows = []
for name, rule in grid.items():
    for var in ("def", "long", "short"):
        rows.append(scan.score(rule, name, var, show=False))
A = pd.concat(rows, ignore_index=True)
A.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\gap\scan1.parquet")
scan.arena.record("gap", "scan1-grid", A.assign(split="found"), f"event-library grid on found: {len(grid)} rules x 3 exits = {len(grid)*3} variants")
cols = ["name", "var", "typ", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
for typ in ("normal", "expiry"):
    x = A[A.typ == typ][cols]
    print(f"\n===== {typ}")
    print(x.to_string(index=False))
