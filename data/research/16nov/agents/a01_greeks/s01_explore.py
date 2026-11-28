"""s01: what is there. Coverage of the pricing items on the c20 family, basic facts about the trades."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
df = lab.trades()
print("rows", len(df), "cols", len(df.columns))
print(df.groupby("family")["book"].nunique())
c20 = df[df.family.isin(["c20", "c20_twin"])]
print(c20.groupby(["family", "book"]).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: (s > 0).mean()),
                                         mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2))

ITEMS = ["delta", "gamma", "theta_min", "theta_pct", "theta_be15", "theta_be", "theta_ratio", "vega", "vanna", "gearing",
         "extrinsic_pct", "intrinsic", "extrinsic", "moneyness_pts", "moneyness_pct", "gamma_theta", "gamma_1pct", "premium", "spread_pct",
         "spread_be_pts", "iv_vs_med", "opt_iv_vs_atm", "e_iv_rv", "e_rv15", "e_iv_atm", "atm_iv_chg1", "atm_iv_chg5", "opt_iv_chg1", "opt_iv_chg5",
         "atm_iv_day_pos", "po_up1", "po_up5", "po_up15", "po_dn15", "po_ever", "po_a", "po_b", "prem_chg5_pct", "prem_chg1_pct", "prem_chg15_pct",
         "prem_off_hi15_pct", "prem_pos15", "prem_rv5", "prem_resp1",
         "speed15", "range15", "rv1", "rv5", "rv15", "rv_ratio", "range_vs_strad", "day_move_vs_strad", "range_now", "strad_now", "strad_vs_open_pct",
         "vix", "dte", "mins_open", "charm_min", "speed_g", "color_min", "vomma", "zomma", "iv_spot_corr15", "strad_chg5", "strad_excess",
         "strad_state", "strad_expanding", "svi_res", "quote_age", "mv60", "mv300", "mv30", "mv120", "er_day", "er60", "er30"]
y = df[df.book == "c20_9y"]
print("\nc20_9y trades", len(y), "days", y.day.nunique())
rows = []
for it in ITEMS:
    col = "w_" + it
    if col not in df.columns:
        rows.append((it, "MISSING", None, None, None, None, None, None)); continue
    s = y[col]
    nn = s.notna().sum()
    dd = y.loc[s.notna(), "day"].nunique()
    if s.dtype.kind in "fiu":
        q = s.quantile([0.05, 0.25, 0.5, 0.75, 0.95]).round(4).tolist()
        rows.append((it, nn, dd, *q))
    else:
        rows.append((it, nn, dd, str(s.dropna().unique()[:6]), None, None, None, None))
print(pd.DataFrame(rows, columns=["item", "n", "days", "q05", "q25", "q50", "q75", "q95"]).to_string())

print("\nper day c20_9y:")
print(y.groupby("day").agg(n=("ret_pct", "size"), win=("ret_pct", lambda s: (s > 0).sum()), sum=("ret_pct", "sum"),
                           dte=("w_dte", "median"), prem=("w_premium", "median"), delta=("w_delta", lambda s: s.abs().median()),
                           iv=("iv_in", "median"), theta_pct=("w_theta_pct", "median"), gear=("w_gearing", "median"),
                           spd=("w_speed15", "median"), po5=("w_po_up5", lambda s: s.notna().sum())).round(3))
print("\nreason counts c20_9y:"); print(y.reason.value_counts())
print("\nret_pct describe:"); print(y.ret_pct.describe())
print(y[["day", "time_in", "rr", "strike", "entry", "exit", "ret_pct", "reason", "hold_s", "peak_pts", "worst_pts", "delta_in", "iv_in", "dte_in",
         "entry_bid", "entry_ask", "trigger_ltp", "fill_delay_s"]].head(30).to_string())
cols = [c for c in df.columns if not c.startswith("w_")]
print(cols)
# all w_ columns mentioning theta, iv, prem, gamma, delta, vega, strad
print([c for c in df.columns if any(k in c for k in ("theta", "iv", "prem", "gamma", "delta", "vega", "strad", "po_", "rv", "gear", "extr", "intr", "spread"))])
