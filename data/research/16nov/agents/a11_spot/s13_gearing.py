"""s13: is 'near expiry' an option-maths effect? The retest book's trades by days to expiry, gearing, gamma/theta,
premium; in premium POINTS and in per cent; quiet and hot apart."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 200)
df = lab.trades()
g = df[df.book == "spot_dc12_t12"].copy()
g["quiet"] = g.w_rv_ratio < 1
g["pts"] = g.exit - g.entry
g["spot_trail_cost_pct"] = 100 * 12 * g.w_delta.abs() / g.entry        # what a 12-point adverse spot move costs, in % of premium
def cell(x):
    bd = x.groupby("day").ret_pct.sum()
    return pd.Series({"n": len(x), "days": x.day.nunique(), "win": round(x.win.mean(), 2), "mean%": round(x.ret_pct.mean(), 2), "sum%": round(x.ret_pct.sum(), 1),
                      "mean_pts": round(x.pts.mean(), 2), "med_prem": round(x.entry.median(), 1), "med_gear": round(x.w_gearing.median(), 0),
                      "avg_win%": round(x[x.ret_pct > 0].ret_pct.mean(), 2), "avg_loss%": round(x[x.ret_pct <= 0].ret_pct.mean(), 2), "days+": int((bd > 0).sum())})
print("by days to expiry (w_dte):")
print(g.groupby("w_dte").apply(cell, include_groups=False).to_string())
print("\nby days to expiry and quiet:")
print(g.groupby(["w_dte", "quiet"]).apply(cell, include_groups=False).to_string())
g["gear_t"] = pd.qcut(g.w_gearing, 3, labels=["low", "mid", "high"])
print("\ngearing terciles:", g.groupby("gear_t", observed=True).w_gearing.agg(["min", "max"]).round(0).to_dict())
print(g.groupby("gear_t", observed=True).apply(cell, include_groups=False).to_string())
print(g.groupby(["gear_t", "quiet"], observed=True).apply(cell, include_groups=False).to_string())
print("\ngearing by day (median):"); print(g.groupby("day").agg(dte=("w_dte", "first"), gear=("w_gearing", "median"), gmin=("w_gearing", "min"), gmax=("w_gearing", "max"), prem=("entry", "median"), theta_pct=("w_theta_pct", "median")).round(1).to_string())
for x in (80, 90, 100, 120):
    a = g[(g.w_gearing >= x)]; b = g[(g.w_gearing < x)]
    aq = a[a.quiet]; bq = b[b.quiet]
    print(f"gearing >= {x}: n {len(a)} days {a.day.nunique()} mean {a.ret_pct.mean():+.2f} | quiet n {len(aq)} win {aq.win.mean():.2f} mean {aq.ret_pct.mean():+.2f} sum {aq.ret_pct.sum():+.1f} || below: n {len(b)} mean {b.ret_pct.mean():+.2f} | quiet n {len(bq)} win {bq.win.mean():.2f} mean {bq.ret_pct.mean():+.2f} sum {bq.ret_pct.sum():+.1f}")
