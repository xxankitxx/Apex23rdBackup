"""s08: is 'quiet retest' (rv_ratio < 1 at the trigger) real on the retest-breakout book spot_dc12_t12?
(a) threshold sweep, (b) day-by-day consistency, (c) first half / second half, (d) by day type and clock,
(e) how rv_ratio relates to the retest itself (fill delay, mv5/mv15/mv60 with the trade), (f) its parts rv1 and rv15."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
df = lab.trades()
g = df[df.book == "spot_dc12_t12"].copy()
print("trades", len(g), "rv_ratio present", g.w_rv_ratio.notna().sum())
print("\n(a) threshold sweep: take when rv_ratio < x")
for x in (0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4):
    a, b = g[g.w_rv_ratio < x], g[g.w_rv_ratio >= x]
    da = a.groupby("day").ret_pct.sum()
    print(f"  < {x:.1f}: n {len(a):3d} win {a.win.mean():.2f} mean {a.ret_pct.mean():+.2f} sum {a.ret_pct.sum():+7.1f} days+ {(da > 0).sum():2d}/{len(da):2d} | >= : n {len(b):3d} win {b.win.mean():.2f} mean {b.ret_pct.mean():+.2f} sum {b.ret_pct.sum():+7.1f}")
print("\n   quintiles of rv_ratio:")
g["q"] = pd.qcut(g.w_rv_ratio, 5)
print(g.groupby("q", observed=True).agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), med=("ret_pct", "median"), sum=("ret_pct", "sum")).round(2).to_string())
print("\n(b) by day: quiet (<1) vs hot (>=1)")
rows = []
for d, x in g.groupby("day"):
    a, b = x[x.w_rv_ratio < 1], x[x.w_rv_ratio >= 1]
    rows.append({"day": d[5:], "n_q": len(a), "win_q": round(a.win.mean(), 2), "mean_q": round(a.ret_pct.mean(), 2), "sum_q": round(a.ret_pct.sum(), 1),
                 "n_h": len(b), "win_h": round(b.win.mean(), 2), "mean_h": round(b.ret_pct.mean(), 2), "sum_h": round(b.ret_pct.sum(), 1)})
t = pd.DataFrame(rows); t["q_better"] = t.mean_q > t.mean_h
print(t.to_string(index=False))
print("days quiet mean > hot mean:", int(t.q_better.sum()), "of", len(t), "| days quiet sum > 0:", int((t.sum_q > 0).sum()), "| days hot sum > 0:", int((t.sum_h > 0).sum()))
print("\n(c) halves")
days = sorted(g.day.unique())
for nm, dd in (("first 6 days", days[:6]), ("last 7 days", days[6:]), ("without 19 Oct", [d for d in days if d != "2026-10-19"])):
    x = g[g.day.isin(dd)]; a, b = x[x.w_rv_ratio < 1], x[x.w_rv_ratio >= 1]
    print(f"  {nm:16s} quiet n {len(a):3d} win {a.win.mean():.2f} mean {a.ret_pct.mean():+.2f} sum {a.ret_pct.sum():+7.1f} | hot n {len(b):3d} win {b.win.mean():.2f} mean {b.ret_pct.mean():+.2f} sum {b.ret_pct.sum():+7.1f}")
print("\n(d) by day type and clock")
trig = g.trigger_t.fillna(g.t_in); g["sod"] = (trig + 19800) % 86400
g["daytype"] = np.where(g.expiry_day, "expiry", np.where(g.w_day_before_expiry.fillna(False).astype(bool), "day_before", "other"))
g["clock"] = np.where(g.sod < 11.5 * 3600, "1_morning", np.where(g.sod < 13.5 * 3600, "2_midday", "3_afternoon"))
g["quiet"] = g.w_rv_ratio < 1
for k in ("daytype", "clock", "rr"):
    print(g.groupby([k, "quiet"]).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_string())
print("\n(e) what a quiet retest looks like (medians)")
cols = ["fill_delay_s", "w_rv1", "w_rv15_spot", "w_rv5", "w_mv5", "w_mv15", "w_mv30", "w_mv60", "w_speed15", "w_prem_chg5_pct", "hold_s", "peak_pts", "worst_pts", "entry"]
cols = [c for c in cols if c in g.columns]
print(g.groupby("quiet")[cols].median().round(2).to_string())
print("\n(f) the parts: rv1 and rv15 alone (median split)")
for c in ("w_rv1", "w_rv15_spot", "w_rv5"):
    if c in g.columns:
        m = g[c].median(); a, b = g[g[c] < m], g[g[c] >= m]
        print(f"  {c} < {m:.2f}: n {len(a)} mean {a.ret_pct.mean():+.2f} win {a.win.mean():.2f} | >= : n {len(b)} mean {b.ret_pct.mean():+.2f} win {b.win.mean():.2f}")
print("\nexit reasons, quiet vs hot:")
g["rs"] = g.reason.astype(str).str.slice(0, 5)
print(pd.crosstab(g.rs, g.quiet))
print(g.groupby("quiet").ret_pct.describe().round(2).to_string())
