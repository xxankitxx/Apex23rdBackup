"""s01: coverage of the breadth / heavyweight / sister-index items on c20_9y and the live pool, per day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 50)

ITEMS = ["breadth_dir", "breadth_n", "breadth60_dir", "breadth900_dir", "breadth_net", "breadth_chg5", "hw_n_with", "hw_disp300",
         "hw_top3_share", "hw_at_ext30", "hw_vol_surge", "hw_book_imb", "lead1_move60", "lead1_move300", "lead3_agree",
         "wmove10", "wmove30", "wmove60", "wmove60_bank", "wmove60_it", "wmove60_energy", "wmove60_other", "basket_gap",
         "bn60", "bn300", "nifty60", "bn_minus_nifty60", "bn_minus_nifty300", "bn_corr30", "bank_z", "fn60", "fn300",
         "sync_dir", "dom_z", "ep_type", "ep_first", "ep_n_cross", "ep_with", "ep_age_s", "lead_s", "agree_same", "agree_other",
         "fires5_same", "fires5_other", "fires30_same", "fires30_other", "flip_n15", "held_same", "held_other"]

df = lab.trades()
print("rows", len(df), "books", df.book.nunique(), "days", df.day.nunique())
print(df.groupby("family").book.nunique())
missing_cols = [i for i in ITEMS if "w_" + i not in df.columns]
print("items not in the dataset:", missing_cols)

c = df[df.book == "c20_9y"].copy()
print("\nc20_9y trades:", len(c), "win rate", round((c.ret_pct > 0).mean(), 3), "mean ret", round(c.ret_pct.mean(), 2),
      "sum", round(c.ret_pct.sum(), 1))
print(c.groupby("day").agg(n=("ret_pct", "size"), win=("win", "sum"), s=("ret_pct", "sum")).round(1))

rows = []
for it in ITEMS:
    col = "w_" + it
    if col not in c.columns:
        continue
    s = c[col]
    ok = s.notna()
    r = {"item": it, "dtype": str(s.dtype), "n_ok": int(ok.sum()), "days_ok": int(c.day[ok].nunique()), "nuniq": int(s.nunique())}
    if s.dtype.kind in "fiu" or s.dtype == bool:
        v = pd.to_numeric(s, errors="coerce")
        r.update(min=round(float(v.min()), 3), q25=round(float(v.quantile(.25)), 3), med=round(float(v.median()), 3),
                 q75=round(float(v.quantile(.75)), 3), max=round(float(v.max()), 3))
    else:
        r["values"] = str(s.value_counts(dropna=False).to_dict())[:120]
    rows.append(r)
cov = pd.DataFrame(rows)
print("\ncoverage on c20_9y:")
print(cov.to_string())

# per-day coverage for a handful
print("\nper-day non-missing counts on c20_9y:")
pick = ["breadth_dir", "breadth60_dir", "hw_n_with", "hw_book_imb", "hw_vol_surge", "bn_corr30", "bank_z", "fn60", "dom_z",
        "ep_type", "agree_same", "fires5_same", "held_same", "hw_at_ext30", "lead_s", "sync_dir", "basket_gap"]
t = c.groupby("day").apply(lambda g: pd.Series({p: int(g["w_" + p].notna().sum()) for p in pick} | {"n": len(g)}))
print(t.to_string())

# the live account trades
a = df[df.book == "conductor"]
print("\nconductor trades:", len(a), "win", int((a.ret_pct > 0).sum()), "sum", round(a.ret_pct.sum(), 1))
print(a.owner_book.value_counts())
# today's trade
t16 = a[a.day == "2026-11-16"]
for it in ITEMS:
    if "w_" + it in t16.columns:
        print(f"  16 Nov {it:20s} {t16['w_' + it].tolist()}")
