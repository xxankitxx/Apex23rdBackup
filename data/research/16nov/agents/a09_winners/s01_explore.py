"""s01: first look. Which books are in the c20 family and its twins, how many trades, how the results split by day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

df = lab.trades()
print("rows", len(df), "cols", len(df.columns))
print(df.family.value_counts())
fam = df[df.family.isin(["c20", "c20_twin"])]
g = fam.groupby("book").agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: (s > 0).mean()),
                            sum_ret=("ret_pct", "sum"), mean_ret=("ret_pct", "mean"), peak=("peak_pts", "mean"))
print(g.round(2))
print()
print("non-photo columns:", [c for c in df.columns if not c.startswith("w_")])
print()
y = df[df.book == "c20_9y"].sort_values("t_in")
cols = ["day", "time_in", "time_out", "rr", "strike", "entry", "exit", "ret_pct", "peak_pts", "worst_pts", "hold_s", "reason", "why", "delta_in", "dte_in"]
print(y[cols].to_string())
print()
print("reasons c20_9y:")
print(y.groupby("reason").agg(n=("ret_pct", "size"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean")).round(1))
t = df[df.book == "c20_9t"].sort_values("t_in")
print()
print(t[cols].to_string())
print("reasons c20_9t:")
print(t.groupby("reason").agg(n=("ret_pct", "size"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean")).round(1))
