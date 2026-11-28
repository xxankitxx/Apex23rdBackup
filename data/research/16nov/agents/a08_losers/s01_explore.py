"""s01: first look. Which books, how many trades, what exit reasons, what columns are present."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

df = lab.trades()
print("rows", len(df), "days", df.day.nunique())
core = [c for c in df.columns if not c.startswith("w_")]
print("core columns:", core)

FAM = ["conductor", "c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "st15_c20_9y", "tp_c20_9y", "pgb_c20_9y", "pm_c20_9y",
       "fx_c20_9y", "fr_c20_9y", "rx_c20_9y", "lw_c20_9y"]
sub = df[df.book.isin(FAM)]
print()
print("per book: n, winners, losers, sum ret, mean ret")
g = sub.groupby("book").agg(n=("ret_pct", "size"), win=("ret_pct", lambda s: int((s > 0).sum())), lose=("ret_pct", lambda s: int((s <= 0).sum())),
                            sum=("ret_pct", "sum"), mean=("ret_pct", "mean"), med_hold=("hold_s", "median"))
print(g.reindex(FAM).round(2))
print()
print("exit reasons, c20_9y:")
y = df[df.book == "c20_9y"]
print(y.groupby(["expiry_day", "reason"]).agg(n=("ret_pct", "size"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean")).round(2))
print()
print("exit reasons, conductor:")
c = df[df.book == "conductor"]
print(c.groupby(["expiry_day", "reason"]).agg(n=("ret_pct", "size"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean")).round(2))
print()
print("conductor owner_book counts:", c.owner_book.value_counts().to_dict())
print()
print(y[["day", "time_in", "time_out", "rr", "strike", "entry", "exit", "ret_pct", "reason", "hold_s", "peak_pts", "worst_pts", "trigger_t", "t_in", "fill_delay_s"]].head(15).to_string())
print()
print("accounts:", sorted(df[df.family == "account"].book.unique()))
print("c20 family:", sorted(df[df.family == "c20"].book.unique()))
print("c20_twin family:", sorted(df[df.family == "c20_twin"].book.unique()))
