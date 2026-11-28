"""s01: what is there. Coverage of the volatility items on c20_9y and siblings; baseline numbers."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)

ITEMS = ["vix", "vix_chg_open", "vix_chg5", "vix_chg15", "vix_chg30", "vix_day_pos", "vix_spot_same5", "strad_state", "strad_chg5",
         "strad_excess", "strad_expanding", "strad_now", "strad_vs_open_pct", "range_vs_strad", "day_move_vs_strad", "rv1", "rv5",
         "rv15_spot", "rv_ratio", "rv5_vs_norm", "range_now", "range_vs_norm", "range5", "range15", "range60", "squeeze", "atr1_15",
         "atm_iv_med", "atm_iv_day_pos", "e_iv_atm", "e_iv_rv", "iv_spot_corr15", "skew_atm", "skew_chg5", "term_atm", "term_chg5",
         "rr100", "fly100", "svi_res", "jump_z", "bp_sig", "cusum", "kv", "kvt"]

df = lab.trades()
print("rows", len(df), "books", df.book.nunique(), "days", df.day.nunique())
print(df.groupby("family").book.nunique())
c = df[df.book == "c20_9y"]
print("\nc20_9y trades", len(c), "win", (c.ret_pct > 0).sum(), "lose", (c.ret_pct <= 0).sum(), "sum", round(c.ret_pct.sum(), 1), "mean", round(c.ret_pct.mean(), 2))
print(c.groupby("day").ret_pct.agg(["count", "sum", lambda s: (s > 0).sum()]).round(1))
missing = [i for i in ITEMS if "w_" + i not in df.columns]
print("\nmissing columns:", missing)
rows = []
for i in ITEMS:
    col = "w_" + i
    if col not in df.columns:
        continue
    s = c[col]
    n = s.notna().sum()
    nd = c[s.notna()].day.nunique()
    kind = str(s.dtype)
    if not pd.api.types.is_numeric_dtype(s) or pd.api.types.is_bool_dtype(s) or s.dropna().nunique() <= 3:
        vals = dict(s.value_counts(dropna=True).head(8))
        rows.append((i, n, nd, kind, str(vals)[:120]))
    else:
        q = s.quantile([0.05, 0.25, 0.5, 0.75, 0.95]).round(3).tolist() if n else []
        rows.append((i, n, nd, kind, str(q)))
print(pd.DataFrame(rows, columns=["item", "n_c20_9y", "days", "dtype", "dist"]).to_string())

print("\nlive pool books and c20 family:")
fam = df[df.family.isin(["c20", "c20_twin"])].groupby(["family", "book"]).ret_pct.agg(["count", "sum", "mean", lambda s: (s > 0).mean()]).round(2)
print(fam.to_string())
print("\nbaseline account:")
res = lab.account()
lab.summary(res, show=True)
