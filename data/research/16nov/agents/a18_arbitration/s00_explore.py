"""s00: what is in the data for the c20 family and its twins; baseline check."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 200)

df = lab.trades()
bt = lab.books_table()
print(bt.columns.tolist())
print(bt[bt["family"].isin(["c20", "c20_twin", "account"])].to_string())
print()
print("baseline:")
base = lab.account()
s = lab.summary(base, show=True)
print("counts:", {d: base[d]["counts"] for d in sorted(base)})
print()
fam = df[df["family"].isin(["c20", "c20_twin"])]
g = fam.groupby("book").agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda x: (x > 0).mean()),
                            mean=("ret_pct", "mean"), sum=("ret_pct", "sum"))
print(g.sort_values("sum", ascending=False).to_string())
print()
B = lab.books_by_day()
d0 = sorted(B)[0]
t0 = B[d0]["c20_9y"]["trades"][0]
print("trade keys:", [k for k in t0 if k != "weather_trig"])
print({k: t0[k] for k in t0 if k != "weather_trig"})
print("n photo items:", len(t0.get("weather_trig") or {}))
