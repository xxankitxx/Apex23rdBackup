"""s03: what the winners give back. Peak against final result for the c20 books and twins; capture by exit reason,
by day type; and the matched pairs c20_9y against c20_9t (same trigger, same contract)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

df = lab.trades()
df["peak_pct"] = 100.0 * df["peak_pts"] / df["entry"]
df["real_pts"] = df["exit"] - df["entry"]
df["giveback_pts"] = df["peak_pts"] - df["real_pts"]
df["giveback_pct"] = df["peak_pct"] - df["ret_pct"]
df["capture"] = np.where(df["peak_pts"] > 0, df["real_pts"] / df["peak_pts"], np.nan)

BOOKS = ["c20_9y", "c20_9t", "c20_9x", "c20_9v", "c20_9s", "c20_9e", "c20_9h", "tp_c20_9y", "st15_c20_9y", "pgb_c20_9y", "fx_c20_9y", "fr_c20_9y"]
print("== 1. every trade: peak %, final %, given back (mean per trade), by book")
rows = []
for b in BOOKS:
    g = df[df.book == b]
    w = g[g.ret_pct > 0]
    rows.append(dict(book=b, n=len(g), winners=len(w), sum_ret=g.ret_pct.sum(), sum_peak=g.peak_pct.sum(),
                     kept_share=g.ret_pct.sum() / g.peak_pct.sum(),
                     win_sum_ret=w.ret_pct.sum(), win_sum_peak=w.peak_pct.sum(), win_capture=w.ret_pct.sum() / w.peak_pct.sum(),
                     win_mean_ret=w.ret_pct.mean(), win_med_capture=w.capture.median(),
                     peaked8_lost=int(((g.peak_pct >= 8) & (g.ret_pct <= 0)).sum()),
                     peaked8=int((g.peak_pct >= 8).sum())))
print(pd.DataFrame(rows).round(2).to_string(index=False))

print()
print("== 2. c20_9y by peak bucket (peak % of entry): how the trade ended")
y = df[df.book == "c20_9y"].copy()
y["pk_bucket"] = pd.cut(y.peak_pct, [-1, 3, 8, 15, 25, 40, 1000], labels=["<3", "3-8", "8-15", "15-25", "25-40", ">40"])
print(y.groupby(["expiry_day", "pk_bucket"], observed=True).agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())),
      sum_peak=("peak_pct", "sum"), sum_ret=("ret_pct", "sum"), mean_ret=("ret_pct", "mean"), mean_giveback=("giveback_pct", "mean")).round(1))
print()
print("same for c20_9t")
t = df[df.book == "c20_9t"].copy()
t["pk_bucket"] = pd.cut(t.peak_pct, [-1, 3, 8, 15, 25, 40, 1000], labels=["<3", "3-8", "8-15", "15-25", "25-40", ">40"])
print(t.groupby(["expiry_day", "pk_bucket"], observed=True).agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())),
      sum_peak=("peak_pct", "sum"), sum_ret=("ret_pct", "sum"), mean_ret=("ret_pct", "mean"), mean_giveback=("giveback_pct", "mean")).round(1))

print()
print("== 3. c20_9y by exit reason: peak and final")
print(y.groupby(["expiry_day", "reason"]).agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())),
      sum_peak=("peak_pct", "sum"), sum_ret=("ret_pct", "sum"), mean_ret=("ret_pct", "mean"), mean_giveback=("giveback_pct", "mean"),
      med_hold_min=("hold_s", lambda s: s.median() / 60)).round(1))

print()
print("== 4. c20_9y by day: sum of peaks, sum of results")
print(y.groupby("day").agg(expiry=("expiry_day", "first"), n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())),
      sum_peak=("peak_pct", "sum"), sum_ret=("ret_pct", "sum"), kept=("ret_pct", lambda s: s.sum()),
      max_ret=("ret_pct", "max"), top1_share=("ret_pct", lambda s: s.max() / max(s[s > 0].sum(), 1e-9))).round(1))

# matched pairs 9y / 9t
print()
print("== 5. matched pairs: c20_9y and c20_9t entered on the same trigger second in the same contract")
a = df[df.book == "c20_9y"].copy()
b = df[df.book == "c20_9t"].copy()
a["trig_s"] = a.trigger_t.round(0)
b["trig_s"] = b.trigger_t.round(0)
m = a.merge(b, on=["day", "trig_s", "key"], suffixes=("_y", "_t"))
print("9y trades", len(a), " 9t trades", len(b), " matched", len(m), " on", m.day.nunique(), "days")
m["d"] = m.ret_pct_y - m.ret_pct_t
m["same_exit"] = (m.t_out_y - m.t_out_t).abs() < 2
print("pairs with the same exit second:", int(m.same_exit.sum()), "; 9t sold earlier:", int((m.t_out_t < m.t_out_y - 2).sum()),
      "; 9t sold later:", int((m.t_out_t > m.t_out_y + 2).sum()))
dif = m[~m.same_exit]
print(f"pairs with a different exit: {len(dif)};  9y better on {int((dif.d > 0).sum())}, 9t better on {int((dif.d < 0).sum())};  "
      f"sum(9y - 9t) = {dif.d.sum():+.1f} %,  median {dif.d.median():+.2f}")
print("  9t-better pairs: sum %+.1f over %d;  9y-better pairs: sum %+.1f over %d" % (dif.d[dif.d < 0].sum(), (dif.d < 0).sum(), dif.d[dif.d > 0].sum(), (dif.d > 0).sum()))
print("  biggest 9y-better pairs:")
print(dif.sort_values("d", ascending=False).head(8)[["day", "time_in_y", "rr_y", "ret_pct_y", "ret_pct_t", "d", "peak_pct_y", "reason_y", "reason_t"]].round(1).to_string(index=False))
print("  by day (different-exit pairs):")
print(dif.groupby("day").agg(exp=("expiry_day_y", "first"), n=("d", "size"), y_better=("d", lambda s: int((s > 0).sum())), t_better=("d", lambda s: int((s < 0).sum())),
      sum_d=("d", "sum"), med_d=("d", "median")).round(1))
print("  expiry against normal:")
print(dif.groupby("expiry_day_y").agg(n=("d", "size"), y_better=("d", lambda s: int((s > 0).sum())), t_better=("d", lambda s: int((s < 0).sum())),
      sum_d=("d", "sum"), med_d=("d", "median"), sum_d_wo_top2=("d", lambda s: s.sort_values().iloc[:-2].sum())).round(1))

# is the photograph the same in the two books at the same trigger?
wcols = [c for c in df.columns if c.startswith("w_")]
diffs = {}
for c in wcols:
    cy, ct = m[c + "_y"], m[c + "_t"]
    if pd.api.types.is_numeric_dtype(cy) and not pd.api.types.is_bool_dtype(cy):
        ne = ~(np.isclose(cy.astype(float), ct.astype(float), equal_nan=True))
    else:
        ne = ~((cy == ct) | (cy.isna() & ct.isna()))
    if ne.sum():
        diffs[c] = int(ne.sum())
print()
print("== 6. photograph items that differ between the two books at the same trigger (count of the %d pairs):" % len(m))
print("  items identical in every pair:", len(wcols) - len(diffs), "of", len(wcols))
print("  ", dict(sorted(diffs.items(), key=lambda kv: -kv[1])[:60]))
m.to_pickle("pairs_yt.pkl")
