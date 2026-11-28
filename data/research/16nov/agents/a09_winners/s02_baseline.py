"""s02: the baseline account, unconditional pool variants (which exit book owns every trade), and photograph coverage
for the items named in the charter."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

base = lab.account()
print("== BASELINE (live pool)")
sb = lab.summary(base, show=True)

REST = ["c20_9s", "c20_9v", "c20_9x"]
variants = {
    "9y alone": ["c20_9y"],
    "9t alone": ["c20_9t"],
    "9x alone": ["c20_9x"],
    "9v alone": ["c20_9v"],
    "9s alone": ["c20_9s"],
    "9e alone": ["c20_9e"],
    "9h alone": ["c20_9h"],
    "tp alone": ["tp_c20_9y"],
    "st15 alone": ["st15_c20_9y"],
    "pgb alone": ["pgb_c20_9y"],
    "pm alone": ["pm_c20_9y"],
    "fx alone": ["fx_c20_9y"],
    "fr alone": ["fr_c20_9y"],
    "9t first": ["c20_9t", "c20_9y"] + REST,
    "tp first": ["tp_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "st15 first": ["st15_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "pgb first": ["pgb_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "9v first": ["c20_9v", "c20_9y", "c20_9s", "c20_9x", "c20_9t"],
    "9e first": ["c20_9e", "c20_9y"] + REST + ["c20_9t"],
    "9h first": ["c20_9h", "c20_9y"] + REST + ["c20_9t"],
    "fx first": ["fx_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "pool without 9t": ["c20_9y"] + REST,
}
rows = []
for name, mem in variants.items():
    r = lab.account(members=mem)
    s = lab.summary(r)
    c = lab.compare(r, base, show=False)
    rows.append(dict(variant=name, sum=s["sum_pct"], wo_best=s["sum_without_best_day"], up=s["days_up"], worst=s["worst_day"],
                     trades=s["trades"], win=s["winners"], lose=s["losers"], exp=s["expiry_sum"], norm=s["normal_sum"],
                     d26=s["by_day"]["2026-10-26"], d27=s["by_day"]["2026-10-27"],
                     diff=c["sum_diff"], better=c["better"], worse=c["worse"], p=c["p_signflip"]))
print()
print(pd.DataFrame(rows).to_string(index=False))

# photograph coverage on the live pool's own trades
df = lab.trades()
pool = df[df.book.isin(lab.LIVE_POOL)]
items = ["w_er_day", "w_regime", "w_expiry_day", "w_dte", "w_strad_state", "w_vix", "w_mins_open", "w_er60", "w_er30", "w_hmm_state",
         "w_chop30", "w_phase_bucket", "w_range_vs_strad", "w_strad_vs_open_pct", "w_rv_ratio", "w_day_before_expiry", "w_regime_with",
         "w_gamma_theta", "w_theta_pct", "w_theta_be15", "w_premium", "w_iv_vs_med", "w_rv5", "w_dir60", "w_pos_in_range"]
print()
print("coverage on live-pool trades (n = %d):" % len(pool))
for it in items:
    if it not in pool.columns:
        print(f"  {it:24s} MISSING COLUMN")
        continue
    s = pool[it]
    nn = s.notna().sum()
    dd = pool.loc[s.notna(), "day"].nunique()
    if not pd.api.types.is_numeric_dtype(s) or pd.api.types.is_bool_dtype(s):
        print(f"  {it:24s} non-null {nn:4d} on {dd:2d} days   values {dict(s.value_counts().head(8))}")
    else:
        print(f"  {it:24s} non-null {nn:4d} on {dd:2d} days   min {s.min():.3f} med {s.median():.3f} max {s.max():.3f}")
