"""s02: missingness of every photograph column by day (c20_9y's trades, the five pool books, all books), day-constant
items (a threshold on them only picks days), and items whose distribution on the LIVE day (16 Nov) sits outside every
replay day (replay artefacts). Writes missing_by_day.csv, col_audit.csv."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 280); pd.set_option("display.max_rows", 700); pd.set_option("display.max_columns", 60)
df = lab.trades()
df = df[df.family != "account"]
wc = [c for c in df.columns if c.startswith("w_")]
days = sorted(df.day.unique())
pool = df[df.book.isin(lab.LIVE_POOL)]
y = df[df.book == "c20_9y"]

rows = []
for c in wc:
    s_all, s_pool, s_y = df[c], pool[c], y[c]
    r = {"col": c, "dtype": str(s_all.dtype), "miss_all": round(s_all.isna().mean(), 3), "miss_pool": round(s_pool.isna().mean(), 3),
         "miss_9y": round(s_y.isna().mean(), 3)}
    md = pool.groupby("day")[c].apply(lambda s: s.isna().mean())
    for d in days:
        r["m_" + d[5:]] = round(float(md.get(d, np.nan)), 2)
    r["miss_day_min"], r["miss_day_max"] = round(float(md.min()), 2), round(float(md.max()), 2)
    # days with the item completely missing in the pool books
    r["days_all_missing"] = int((md >= 0.999).sum())
    # within-day vs between-day variance (numeric)
    if s_all.dtype.kind in "fiu" or str(s_all.dtype) in ("bool", "boolean"):
        v = pd.to_numeric(df[c].astype("float64"), errors="coerce")
        g = v.groupby(df.day)
        tot = v.var()
        within = (g.var() * (g.count() - 1)).sum() / max(v.notna().sum() - g.ngroups, 1)
        r["nuniq"] = int(v.nunique())
        r["between_share"] = round(float(1 - within / tot), 3) if tot and tot > 0 else np.nan     # 1 = a pure day label
        r["day_const_days"] = int((g.nunique() <= 1).sum())
        # live vs replay: where does the live-day median sit among replay-day medians
        med = g.median()
        rep = med[[d for d in days if d != "2026-11-16"]].dropna()
        lv = med.get("2026-11-16", np.nan)
        if len(rep) >= 5 and lv == lv:
            r["live_med"], r["rep_med_min"], r["rep_med_max"] = float(lv), float(rep.min()), float(rep.max())
            r["live_outside"] = bool(lv < rep.min() - 1e-12 or lv > rep.max() + 1e-12)
    else:
        r["nuniq"] = int(s_all.nunique())
        vc = df.groupby("day")[c].agg(lambda s: s.dropna().nunique())
        r["day_const_days"] = int((vc <= 1).sum())
    rows.append(r)
A = pd.DataFrame(rows)
A.to_csv("col_audit.csv", index=False)
print("columns", len(A))
print("\n== columns with day-dependent missingness in the pool books (missing 100 % on some day, present on another) ==")
t = A[(A.days_all_missing > 0) & (A.miss_day_min < 0.999)].sort_values("days_all_missing", ascending=False)
print(t[["col", "miss_pool"] + ["m_" + d[5:] for d in days]].to_string(index=False))
print("\n== columns with strongly uneven missingness by day (max - min >= 0.5, not in the list above) ==")
t2 = A[((A.miss_day_max - A.miss_day_min) >= 0.5) & ~A.col.isin(t.col)]
print(t2[["col", "miss_pool"] + ["m_" + d[5:] for d in days]].to_string(index=False))
print("\n== columns missing everywhere (>= 99 % of pool trades) ==")
print(A[A.miss_pool >= 0.99].col.tolist())
print("\n== day labels: numeric columns whose variance is >= 90 % BETWEEN days ==")
t3 = A[(A.between_share >= 0.90)].sort_values("between_share", ascending=False)
print(t3[["col", "dtype", "nuniq", "between_share", "day_const_days", "miss_pool"]].to_string(index=False))
print("\n== live day outside the range of every replay day's median ==")
t4 = A[A.live_outside == True]
print(t4[["col", "live_med", "rep_med_min", "rep_med_max", "miss_pool", "between_share"]].to_string(index=False))
print("\n== constant columns (one value) ==")
print(A[A.nuniq <= 1].col.tolist())
