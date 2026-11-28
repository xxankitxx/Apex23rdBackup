"""s01: which books are in family 'spot', their record by day."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 500)
df = lab.trades()
bt = lab.books_table()
print(bt[bt.family == "spot"].to_string())
s = df[df.family == "spot"]
print("spot trades", len(s), "books", s.book.nunique())
# trade-level
g = s.groupby("book").agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("win", "mean"), mean=("ret_pct", "mean"),
                          sum=("ret_pct", "sum"), med=("ret_pct", "median"), hold=("hold_s", "median")).round(2)
print(g.sort_values("sum", ascending=False).to_string())
# day result per book: all-in compounding from pnl_rs (own account)
B = lab.books_by_day()
rows = []
for day in lab.DISCOVERY:
    for b, v in B[day].items():
        if v["family"] != "spot":
            continue
        pnl = sum((t.get("pnl_rs") or 0.0) for t in v["trades"])
        rows.append({"day": day[5:], "book": b, "pct": pnl / 1000.0, "n": len(v["trades"])})
d = pd.DataFrame(rows)
pv = d.pivot(index="book", columns="day", values="pct").round(0)
pv["SUM"] = pv.sum(axis=1); pv["up"] = (pv.drop(columns="SUM") > 0).sum(axis=1); pv["noBest"] = pv["SUM"] - pv.drop(columns=["SUM", "up"]).max(axis=1)
print("\nday result % of own Rs 1,00,000 account (pnl_rs/1000):")
print(pv.sort_values("SUM", ascending=False).to_string())
pn = d.pivot(index="book", columns="day", values="n")
print("\ntrades per day:"); print(pn.to_string())
