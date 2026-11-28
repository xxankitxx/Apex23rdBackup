"""s02: own-book results by scenario (expiry / day-before-expiry / other normal; hour; side) for the charter books,
and the calendar of the 13 sessions."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

BOOKS = ["fade20", "fade60", "fade60x", "fade3x", "orbfade", "thr_sis", "thr_hw", "fade_switch", "fade_switch_r002",
         "straddle_spike", "premium_momentum"]
df = lab.trades()
d = df[df.book.isin(BOOKS)].copy()

# calendar: the day type of each session
cal = df.groupby("day").agg(expiry_day=("expiry_day", "first"), dte=("dte_in", "median"),
                            w_dte=("w_dte", "median"), dbe=("w_day_before_expiry", lambda s: s.dropna().iloc[0] if s.notna().any() else None)).reset_index()
print(cal.to_string(index=False))
D1 = {"2026-10-26", "2026-11-06", "2026-11-16"}          # sessions with exactly one trading session left (thr books traded)
def daytype(x):
    return "expiry" if x in lab.EXPIRY else ("d1" if x in D1 else "far")
d["daytype"] = d.day.map(daytype)
d["hour"] = (d.sod_in // 3600).astype(int)
d["hb"] = pd.cut(d.sod_in, [0, 9.75 * 3600, 10.5 * 3600, 11.5 * 3600, 13 * 3600, 14.25 * 3600, 24 * 3600],
                 labels=["0915-0945", "0945-1030", "1030-1130", "1130-1300", "1300-1415", "1415-close"])


def tab(g, by):
    return g.groupby(by, observed=True).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: int((s > 0).sum())),
                                            sum=("ret_pct", "sum"), mean=("ret_pct", "mean"), med=("ret_pct", "median")).round(2)


for b in BOOKS:
    g = d[d.book == b]
    print("\n=====", b, "n", len(g), "sum", round(g.ret_pct.sum(), 1))
    print(tab(g, "daytype").to_string())
    if len(g) >= 30:
        print(tab(g, "hb").to_string())
        print(tab(g, ["daytype", "hb"]).to_string())
        print(tab(g, "rr").to_string())
        print(tab(g, "reason").sort_values("n", ascending=False).head(8).to_string())

# the "why" texts of the three old-style books
for b in ["fade_switch", "straddle_spike", "premium_momentum"]:
    g = d[d.book == b]
    print("\n", b, "why samples:")
    for s in g.why.dropna().unique()[:6]:
        print("   ", str(s)[:200])
    print("   hold_s median", g.hold_s.median(), "ret mean", g.ret_pct.mean().round(3))
