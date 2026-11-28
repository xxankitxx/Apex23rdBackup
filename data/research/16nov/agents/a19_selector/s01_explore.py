"""s01: look at the material. Books, families, trades per book and day, the cell items' coverage."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 50)
df = lab.trades()
bt = lab.books_table()
print(bt.columns.tolist())
print(bt.head(5).to_string())
print("families:", bt["family"].value_counts().to_dict())
print("trades", len(df), "books", df.book.nunique(), "days", df.day.nunique())

g = df.groupby(["family", "book"]).agg(n=("ret_pct", "size"), days=("day", "nunique"), mean=("ret_pct", "mean"),
                                       wr=("win", "mean"), s=("ret_pct", "sum"), dmin=("delta_in", lambda x: np.nanmin(np.abs(x))),
                                       dmed=("delta_in", lambda x: np.nanmedian(np.abs(x)))).round(2)
print(g.to_string())

for c in ["w_er_day", "w_regime_with", "w_regime", "w_mins_open", "w_phase_bucket", "w_dte", "w_day_before_expiry", "expiry_day", "sod_in",
          "w_delta", "delta_in", "trigger_t", "w_vwap_side_with", "w_ep_with", "w_pos_in_range", "w_strad_state", "w_hmm_state",
          "w_range_vs_strad", "w_er60", "w_dir60"]:
    if c in df.columns:
        s = df[c]
        print(f"{c:22s} non-null {s.notna().mean():.3f}  dtype {s.dtype}  sample {s.dropna().unique()[:8]}")
    else:
        print(c, "MISSING COLUMN")
print(df.groupby("day")[["w_er_day", "w_regime_with", "w_mins_open", "w_ep_with", "w_vwap_side_with"]].apply(lambda x: x.notna().mean()).round(2))
print(df[["w_er_day", "w_mins_open", "sod_in"]].describe().round(3))
print("src:", df.src.value_counts().to_dict())
