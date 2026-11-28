"""s10: every t28 / lvl / edge book as a YIELDING guest behind the c20 pool (ysim), no scenario gate.
The c20 trades of today's account are all kept; the guest fills idle time and is sold when a c20 trigger arrives."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab
import ysim
import pandas as pd

pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
base = lab.account()
sb = lab.summary(base, show=True)
bt = lab.books_table()
books = bt[bt.family.isin(["t28", "lvl", "edge"])].book.tolist()
rows, det = [], {}
for b in books:
    res, info = ysim.run([b], base=base)
    r, c = ysim.line(b, res, base, info)
    rows.append(r); det[b] = (c, info)
out = pd.DataFrame(rows).sort_values("diff", ascending=False)
print(out.to_string(index=False))
out.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s10_yield_blind.csv", index=False)
print("\nday-by-day difference to the live account (yielding guest):")
for b in out.variant:
    c, info = det[b]
    print(f"{b:18s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items()))
# the trades that were cut short, for the base book
c, info = det["lvl_trail_re"]
r = pd.DataFrame(info["rows"])
print("\nlvl_trail_re as a yielding guest:", info["counts"])
print(r[r.cut].to_string(index=False))
print("cut trades: as sold at the c20 trigger", round(r[r.cut].ret.sum(), 1), "; had they been held to their own exit", round(r[r.cut].full_ret.sum(), 1))
print(r.groupby(["ep_type", "cut"]).agg(n=("ret", "size"), win=("ret", lambda s: (s > 0).mean()), mean=("ret", "mean"), sum=("ret", "sum"), days=("day", "nunique")).round(2))
