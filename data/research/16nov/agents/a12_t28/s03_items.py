"""s03: which photograph items are present on the t28 / lvl / edge trades (coverage by day), for the scenario splits."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 600)
df = lab.trades()
fam = df[df.book.isin(["lvl_trail_re", "t28_fill", "edge_bracket_only", "edge_breakout", "t28_fwd"])].copy()
items = ["w_er_day", "w_er60", "w_er30", "w_dir60", "w_regime", "w_regime_with", "w_hmm_state", "w_chop30", "w_vwap_ext", "w_vwap_side_with",
         "w_pos_in_range", "w_ma_stack", "w_vix", "w_rv5", "w_rv_ratio", "w_strad_state", "w_strad_vs_open_pct", "w_range_vs_strad",
         "w_mins_open", "w_phase_bucket", "w_dte", "w_day_before_expiry", "w_iv_vs_med", "w_e_iv_rv", "w_theta_pct", "w_gamma_theta",
         "w_extrinsic_pct", "w_gearing", "w_theta_be15", "w_n_today", "w_streak", "w_n_losses_today", "w_dd_today", "w_day_range_pts", "w_range_pts",
         "w_day_type", "w_trend_day", "w_atr", "w_mv60", "w_mv300", "w_dist_hi", "w_dist_lo", "w_fut_buildup_with", "w_ep_with", "w_force_with",
         "w_adv_vetoes", "w_agree_same", "w_fires5_same", "w_held_same", "w_premium", "w_delta", "w_spread_pct", "w_prem_chg5_pct"]
cov = []
for c in items:
    if c not in fam.columns:
        cov.append({"item": c, "present": "NO COLUMN"})
        continue
    s = fam[c]
    r = {"item": c, "present": round(s.notna().mean(), 2), "days": fam[s.notna()].day.nunique()}
    try:
        if str(s.dtype) in ("string", "boolean", "object", "str"):
            r["values"] = dict(s.value_counts().head(6))
        else:
            q = s.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).round(3).tolist()
            r["values"] = q
    except Exception as e:  # noqa
        r["values"] = str(e)
    cov.append(r)
print(pd.DataFrame(cov).to_string(index=False))
# look for other trend / range / vol style names
names = [c for c in df.columns if c.startswith("w_")]
for kw in ("range", "trend", "day", "vol", "atr", "strad", "exp", "dte", "regime", "chop", "er", "gap", "open"):
    print(kw, [c for c in names if kw in c][:60])
