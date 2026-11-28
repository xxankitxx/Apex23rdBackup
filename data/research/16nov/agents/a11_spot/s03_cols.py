"""s03: coverage and distribution of the coarse-split photograph items on the spot family's trades."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 500)
df = lab.trades()
s = df[df.family == "spot"]
cols = ["w_er_day", "w_er60", "w_er30", "w_regime", "w_regime_with", "w_hmm_state", "w_chop30", "w_vix", "w_rv5", "w_rv_ratio", "w_strad_state",
        "w_strad_vs_open_pct", "w_range_vs_strad", "w_iv_vs_med", "w_dte", "w_day_before_expiry", "w_mins_open", "w_phase_bucket",
        "w_dir60", "w_vwap_side_with", "w_pos_in_range", "w_ma_stack", "w_ep_with", "w_fut_buildup_with", "w_n_today", "w_streak",
        "w_day_range_pts", "w_range_mode", "w_atr", "w_trend_with", "w_with_trend", "w_dir_day_with", "w_day_dir_with", "w_mv300", "w_mv60",
        "w_e_iv_rv", "w_gearing", "w_theta_pct", "w_extrinsic_pct", "w_spread_pct", "w_premium", "w_delta", "w_adv_vetoes", "w_force_with",
        "w_dist_hi", "w_dist_lo", "w_held_same", "w_agree_same", "w_fires5_same"]
for c in cols:
    if c not in s.columns:
        print(f"{c:24s} MISSING"); continue
    v = s[c]
    cov = v.notna().mean()
    cov_days = s[v.notna()].day.nunique()
    if str(v.dtype) in ("string", "boolean", "object") or v.nunique() < 8:
        print(f"{c:24s} cov {cov:.2f} days {cov_days:2d}  values {dict(v.value_counts(dropna=False).head(8))}")
    else:
        q = v.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).round(3).tolist()
        print(f"{c:24s} cov {cov:.2f} days {cov_days:2d}  q10..q90 {q}")
# all columns with 'day' 'range' 'trend' 'regime' 'vol' in name
print([c for c in s.columns if any(k in c for k in ("regime", "trend", "range", "expiry", "dte", "phase", "vix", "strad", "er_", "hmm"))])
# per day: dte_in, w_dte, day_before
print(s.groupby("day").agg(dte=("dte_in", "median"), wdte=("w_dte", "median"), dbe=("w_day_before_expiry", "first"), vix=("w_vix", "median"),
                           er_day=("w_er_day", "median"), covreg=("w_regime_with", lambda x: x.notna().mean())).round(2).to_string())
print(s.why.str.slice(0, 14).value_counts().head(20))
