"""s00: list every photograph column with its dtype and coverage on c20_9y (to know what exists)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

df = lab.trades()
g = df[df.book == "c20_9y"]
cols = [c for c in df.columns if c.startswith("w_")]
out = []
for c in cols:
    out.append(f"{c[2:]}:{str(df[c].dtype)[:5]}:{int(g[c].notna().sum())}")
print(len(cols))
print("  ".join(out))
print()
print([c for c in df.columns if not c.startswith("w_")])
print(g[["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "why", "delta_in", "hold_s", "fill_delay_s"]].to_string())
