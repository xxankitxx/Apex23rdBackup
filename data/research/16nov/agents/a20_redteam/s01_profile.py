"""s01: profile of the dataset. Days, books per day, trades per day; photograph column types; column presence by day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 60)
df = lab.trades()
print("rows", len(df), "cols", len(df.columns))
wc = [c for c in df.columns if c.startswith("w_")]
print("photograph columns", len(wc))
print(df.groupby(["day", "src"]).agg(books=("book", "nunique"), trades=("ret_pct", "size")).to_string())
print()
print("c20_9y by day:")
c = df[df.book == "c20_9y"]
print(c.groupby("day").agg(n=("ret_pct", "size"), win=("win", "sum"), sum=("ret_pct", "sum")).round(1).to_string())
print("c20_9y total", len(c), "wins", int(c.win.sum()), "sum", round(c.ret_pct.sum(), 1))
print()
print("conductor by day:")
c2 = df[df.book == "conductor"]
print(c2.groupby("day").agg(n=("ret_pct", "size"), win=("win", "sum"), sum=("ret_pct", "sum")).round(1).to_string())
# dtypes
kinds = {}
for col in wc:
    dt = str(df[col].dtype)
    kinds.setdefault(dt, []).append(col)
for k, v in kinds.items():
    print(k, len(v))
print("string cols:", kinds.get("string", []))
print("boolean cols:", kinds.get("boolean", []))
# books per day present that are not present on other days
bd = {d: set(g.book.unique()) for d, g in df.groupby("day")}
allb = set().union(*bd.values())
for d in sorted(bd):
    miss = sorted(allb - bd[d])
    print(d, "books with trades", len(bd[d]), "missing:", miss[:30], "..." if len(miss) > 30 else "")
print("w_v by day:")
print(df.groupby("day")["w_v"].agg(["min", "max", "count"]).to_string())
for col in ("w_v2_error", "w_v3_error", "w_v4_error", "w_v5_error", "w_v5_missing"):
    if col in df.columns:
        print(col, df[col].notna().sum(), df[col].dropna().astype(str).value_counts().head(8).to_dict())
