"""s02: the 88 c20_9y trades with the main volatility items, to read by eye; plus the return distribution."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 300); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
df = lab.trades()
c = df[df.book == "c20_9y"].sort_values(["day", "sod_in"]).copy()
c["hm"] = c.sod_in.apply(lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}")
cols = ["day", "hm", "rr", "ret_pct", "reason", "dte_in", "iv_in", "w_vix_chg_open", "w_vix_chg5", "w_vix_day_pos", "w_strad_state", "w_strad_chg5",
        "w_strad_excess", "w_strad_vs_open_pct", "w_range_vs_strad", "w_day_move_vs_strad", "w_rv_ratio", "w_range_vs_norm", "w_squeeze",
        "w_atm_iv_day_pos", "w_e_iv_rv", "w_iv_spot_corr15", "w_jump_z", "w_cusum", "w_kvt"]
x = c[cols].copy()
x.columns = [k.replace("w_", "") for k in cols]
for k in x.columns:
    if pd.api.types.is_float_dtype(x[k]):
        x[k] = x[k].round(2)
print(x.to_string(index=False))
print("\nreturn distribution:", c.ret_pct.describe().round(2).to_dict())
print("losers mean", round(c[c.ret_pct <= 0].ret_pct.mean(), 2), "winners mean", round(c[c.ret_pct > 0].ret_pct.mean(), 2),
      "winners median", round(c[c.ret_pct > 0].ret_pct.median(), 2))
print("top 10 winners:", sorted(c.ret_pct.round(1).tolist())[-10:])
print("reasons:", c.reason.value_counts().to_dict())
print("by rr:", c.groupby("rr").ret_pct.agg(["count", "sum", "mean"]).round(2).to_dict())
print("expiry vs not:", c.groupby("expiry_day").ret_pct.agg(["count", "sum", "mean", lambda s: (s > 0).mean()]).round(2).to_dict())
