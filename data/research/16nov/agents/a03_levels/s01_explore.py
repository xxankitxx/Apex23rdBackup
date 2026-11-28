"""s01: what is there. Availability of the level items on c20_9y and the live pool, basic distributions."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 50)

ITEMS = """dist_hi dist_lo or_pos or15_pos or30_pos or45_pos or_late range_on to_pdh to_pdl to_pdc pd_range range_vs_pd
inside_pd pivot_dist piv_next_ahead strike50_ahead strike_pin round_dist swing_ahead swing_behind sl_room_up_pct
sl_room_dn_pct sl_n_res sl_n_sup sl_next_res wall_up wall_dn wall_room gex_regime gex_balance gex_flip_ahead
gex_wall_ahead gex_wall_behind max_pain_dist hi_age_min lo_age_min gap_pts gap_filled""".split()

df = lab.trades()
print("all trades", len(df), "books", df.book.nunique(), "days", df.day.nunique())
print(df.groupby("family").size())
c = df[df.book == "c20_9y"].copy()
print("\nc20_9y trades", len(c), "win", (c.ret_pct > 0).sum(), "lose", (c.ret_pct <= 0).sum(), "sum", round(c.ret_pct.sum(), 1))
print(c.groupby("day").agg(n=("ret_pct", "size"), s=("ret_pct", "sum"), w=("ret_pct", lambda x: (x > 0).sum())))

rows = []
for it in ITEMS:
    col = "w_" + it
    if col not in df.columns:
        rows.append((it, "MISSING COLUMN", 0, 0, "", ""))
        continue
    s = c[col]
    nn = s.notna().sum()
    days = c.loc[s.notna(), "day"].nunique()
    if not pd.api.types.is_numeric_dtype(s) or pd.api.types.is_bool_dtype(s):
        desc = str(s.value_counts(dropna=False).to_dict())[:110]
    else:
        s = s.astype(float)
        q = s.quantile([0, .1, .25, .5, .75, .9, 1]).round(2).tolist()
        desc = " ".join(str(x) for x in q)
    alln = df[col].notna().sum()
    rows.append((it, str(s.dtype), nn, days, alln, desc))
print()
print(pd.DataFrame(rows, columns=["item", "dtype", "n_c20_9y", "days", "n_all", "min p10 p25 p50 p75 p90 max / counts"]).to_string())

print("\ncolumns that look like levels but not in my list:")
lv = [x for x in df.columns if any(k in x for k in ("room", "wall", "piv", "pd", "swing", "dist", "gex", "_or", "or_", "gap", "level", "lvl", "sl_", "hi", "lo_", "strike", "round", "pin", "range"))]
print(sorted(set(lv) - set("w_" + i for i in ITEMS)))

print("\nlive pool siblings")
for b in lab.LIVE_POOL + ["tp_c20_9y", "st15_c20_9y"]:
    x = df[df.book == b]
    print(b, len(x), "win", (x.ret_pct > 0).sum(), "sum", round(x.ret_pct.sum(), 1), "days", x.day.nunique())

print("\nreasons c20_9y:", c.reason.value_counts().to_dict())
print(c[["day", "time_in", "rr", "strike", "entry", "exit", "ret_pct", "reason", "peak_pts", "worst_pts", "spot_in", "fut_in", "delta_in"]].to_string())
