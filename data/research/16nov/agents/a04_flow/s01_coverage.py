"""s01: coverage of the 44 flow / OI / futures-book items on c20_9y and on the live account, by day.
Also the baseline account and the basic numbers of c20_9y."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 60)

ITEMS = ("oi_own_chg5 oi_own_chg15 oi_own_chg30 oi_other_chg5 oi_other_chg15 oi_other_chg30 oi_net_help5 oi_net_help15 "
         "oi_net_help30 oi_own_chg_open own_oi own_vol_oi own_oi_share own_vs_opp_oi fut_oi_chg5 fut_oi_chg30 fut_buildup "
         "fut_buildup_with pcr pcr_chg30 fut_imb_q fut_imb_o fut_imb_t_chg30 e_fut_imb5 e_fut_ofi60 agg_net agg_with_rs "
         "fut_vol_surge fut_vol_accel fut_vol_vs_norm with_vol_share60 with_vol_share300 cp_vol_tilt60 cp_vol_tilt_chg "
         "opt_book_imb opt_imb_chg30 opt_depth_ratio hk_ratio rest_with_rs rest_opp_rs fut_opp_q fut_opp_o fut_pulled absorb60 "
         "kyle_lambda fut_lead opt_lead basis basis_chg60 e_basis_dev").split()

df = lab.trades()
print("rows", len(df), "cols", len(df.columns))
missing = [i for i in ITEMS if "w_" + i not in df.columns]
print("items not in the data:", missing)
ITEMS = [i for i in ITEMS if "w_" + i in df.columns]
print("items:", len(ITEMS))

print("\n== the live account baseline ==")
res = lab.account()
lab.summary(res, show=True)

for book in ("c20_9y", "conductor"):
    g = df[df.book == book]
    print(f"\n== {book}: trades {len(g)}, winners {int(g.win.sum())}, mean ret {g.ret_pct.mean():.2f}, sum ret {g.ret_pct.sum():.1f} ==")
    print(g.groupby("day").agg(n=("ret_pct", "size"), win=("win", "sum"), sum=("ret_pct", "sum")).round(1).T.to_string())
    rows = []
    for i in ITEMS:
        c = g["w_" + i]
        r = {"item": i, "dtype": str(c.dtype), "n_ok": int(c.notna().sum()), "days_ok": int(g.loc[c.notna(), "day"].nunique())}
        if pd.api.types.is_numeric_dtype(c) and c.dtype != "boolean":
            q = c.dropna().astype(float)
            if len(q):
                r.update(min=q.min(), q25=q.quantile(.25), med=q.median(), q75=q.quantile(.75), max=q.max())
        else:
            r["values"] = dict(c.value_counts(dropna=True).head(8))
        rows.append(r)
    print(pd.DataFrame(rows).to_string())

print("\n== coverage of items by day on c20_9y (count non-missing / trades) ==")
g = df[df.book == "c20_9y"]
cov = g.groupby("day")[["w_" + i for i in ITEMS]].count().T
cov.loc["TRADES"] = g.groupby("day").size()
print(cov.to_string())

print("\n== family sizes ==")
print(df.groupby("family").agg(books=("book", "nunique"), n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean")).round(3).to_string())
print("\nc20 family books:")
print(df[df.family.isin(["c20", "c20_twin"])].groupby(["family", "book"]).agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_string())
