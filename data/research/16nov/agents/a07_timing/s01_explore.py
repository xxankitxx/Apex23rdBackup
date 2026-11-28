"""s01: what is there. Charter items, their availability, the live account's trades one by one."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)

ITEMS = ["mins_open", "phase", "phase_bucket", "weekday", "dte", "day_before_expiry", "expiry_day", "hrs_to_expiry", "mins_to_flat",
         "after_break", "event", "gap_pts", "gap_filled", "open_side_min", "n_today", "ret_today", "streak", "n_losses_today", "dd_today",
         "n_same_side_today", "all_n_today", "all_win_today", "all_last_same_s", "all_last_same_won", "all_last5_same_win", "req_first",
         "req_retry_n", "last_exit_s", "last_won", "last_reason", "last_same_side", "since_last_loss_s", "last_ret_pct"]

df = lab.trades()
print("rows", len(df), "books", df.book.nunique(), "days", sorted(df.day.unique()))
print("families:", df.groupby("family").size().to_dict())
acc = df[df.book == "conductor"].copy()
print("\nconductor rows", len(acc))
c9 = df[df.book == "c20_9y"].copy()
print("c20_9y rows", len(c9))

print("\n== availability of charter items (non-null count) ==")
rows = []
for it in ITEMS:
    c = "w_" + it
    if c not in df.columns:
        rows.append((it, "ABSENT", None, None, None)); continue
    rows.append((it, int(df[c].notna().sum()), int(acc[c].notna().sum()), int(c9[c].notna().sum()),
                 str(sorted(df.loc[df[c].notna(), "day"].unique())[0]) if df[c].notna().any() else None))
print(pd.DataFrame(rows, columns=["item", "all_nonnull", "conductor_nonnull", "c20_9y_nonnull", "first_day"]).to_string())

print("\n== distinct values of the categorical ones (c20_9y) ==")
for it in ["phase", "phase_bucket", "weekday", "dte", "day_before_expiry", "expiry_day", "after_break", "event", "gap_filled", "req_first"]:
    c = "w_" + it
    if c in c9.columns:
        print(it, c9[c].value_counts(dropna=False).to_dict())

print("\n== day table: weekday, dte, day_before_expiry, after_break, event, gap ==")
g = c9.groupby("day").agg(weekday=("w_weekday", "first"), dte=("w_dte", "first"), dbe=("w_day_before_expiry", "first"),
                          exp=("w_expiry_day", "first"), brk=("w_after_break", "first"), event=("w_event", "first"),
                          n=("ret_pct", "size"), sum_ret=("ret_pct", "sum"), win=("win", "mean"))
print(g.to_string())

print("\n== the live account, trade by trade ==")
res = lab.account()
lab.summary(res, show=True)
for d in sorted(res):
    r = res[d]
    print(f"\n{d} day {r['ret_day_pct']:+.1f}%  counts {r['counts']}")
    for i, t in enumerate(r["trades"]):
        w = t.get("weather_trig") or {}
        print(f"   #{i+1} {t.get('time_in')}-{t.get('time_out')} {t['src']:8s} {t.get('rr')} {t.get('strike')} ret {t['ret_pct']:+6.1f}% pnl {t['pnl_rs']:+9.0f} "
              f"mins_open {w.get('mins_open')} n_today(book) {w.get('n_today')} streak {w.get('streak')} reason {t.get('reason')}")
print("\nkeys of a taken trade:", sorted(res["2026-11-16"]["trades"][0].keys()))
print("record keys:", sorted(res["2026-11-16"].keys()))
