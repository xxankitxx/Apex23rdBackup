"""s01: overview of the live family's trades and the coverage of the trend items."""
from common import *

df = load()
print("rows", len(df), "cols", len(df.columns))
for b in LIVE + ["conductor"]:
    g = df[df.book == b]
    print(b, "n", len(g), "win", round((g.ret_pct > 0).mean(), 3), "mean", round(g.ret_pct.mean(), 2), "sum", round(g.ret_pct.sum(), 1),
          "days", g.day.nunique())

g = book(df, "c20_9y")
print("\ncoverage of the trend items on c20_9y (non-missing of %d):" % len(g))
for it in ITEMS:
    c = "w_" + it
    if c not in g.columns:
        print(it, "ABSENT")
        continue
    s = g[c]
    nn = int(s.notna().sum())
    days = int(g[s.notna()].day.nunique())
    if it in CAT:
        desc = {str(k): int(v) for k, v in s.astype(object).value_counts(dropna=False).head(8).items()}
    else:
        x = num(s)
        desc = "min %.2f q25 %.2f med %.2f q75 %.2f max %.2f" % (x.min(), x.quantile(.25), x.median(), x.quantile(.75), x.max())
    print(f"{it:16s} n {nn:3d} days {days:2d} dtype {str(s.dtype):14s} {desc}")

print("\nall c20_9y trades:")
cols = ["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "hold_s", "delta_in", "w_er_day", "w_er60", "w_dir60", "w_regime",
        "w_regime_with", "w_vwap_side_with", "w_pos_dir", "w_ma_stack"]
print(g[cols].to_string())
print("\nreasons:", g.reason.value_counts().to_dict())
print("why sample:", g.why.head(5).tolist())
