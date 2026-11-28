"""s03: which photograph items can a scenario for these books even be evaluated on? Coverage by day and the value
ranges of the handful of items I will use for the coarse scenarios."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()
FAM = ["gen2_n", "gen2_p", "gen2_s", "v1_grid", "apex", "control"]
d = df[df.family.isin(FAM)].copy()
ITEMS = ["er_day", "er60", "er30", "chop30", "dir60", "regime", "regime_with", "hmm_state", "vix", "rv5", "rv1", "rv_ratio",
         "strad_state", "strad_vs_open_pct", "range_vs_strad", "range_vs_norm", "rv5_vs_norm", "phase_bucket", "mins_open",
         "dte", "pos_in_range", "vwap_ext", "day_before_expiry", "mv60", "mv300", "mv30", "mv15", "spread_pct", "premium", "delta",
         "theta_pct", "gearing", "iv_vs_med", "reversals60", "range_now", "new_highs", "new_lows", "gex_regime", "breadth_dir",
         "trend_day", "day_type", "or_state", "range_mode", "day_leg", "day_range", "extrinsic_pct"]
cov = {}
for it in ITEMS:
    c = "w_" + it
    if c not in d.columns:
        cov[it] = "ABSENT"
        continue
    cov[it] = d.groupby("day")[c].apply(lambda s: round(s.notna().mean(), 2)).to_dict()
for it, v in cov.items():
    if v == "ABSENT":
        print(f"{it:20s} ABSENT")
    else:
        print(f"{it:20s} " + " ".join(f"{x[5:]}:{v[x]:.2f}" for x in sorted(v)))
print()
for it in ITEMS:
    c = "w_" + it
    if c not in d.columns:
        continue
    s = d[c]
    if not pd.api.types.is_numeric_dtype(s) or pd.api.types.is_bool_dtype(s):
        print(it, s.value_counts(dropna=False).head(10).to_dict())
    else:
        print(it, s.astype(float).describe(percentiles=[.1, .25, .5, .75, .9]).round(3).to_dict())
# any column that looks like a day-type label
print([c for c in d.columns if any(k in c for k in ("day_", "range", "trend", "regime", "type", "state"))])
# per-day constants: the day as it looked at each hour (median er_day by day and hour) to see how days separate
d["hr"] = (d.sod_in // 3600).astype(int)
print(d.pivot_table(index="day", columns="hr", values="w_er_day", aggfunc="median").round(2).to_string())
print(d.pivot_table(index="day", columns="hr", values="w_vix", aggfunc="median").round(2).to_string())
print(d.pivot_table(index="day", columns="hr", values="w_range_now", aggfunc="median").round(1).to_string() if "w_range_now" in d else "")
print(d.pivot_table(index="day", columns="hr", values="w_rv5", aggfunc="median").round(2).to_string())
