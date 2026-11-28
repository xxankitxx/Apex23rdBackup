"""s15: leak checks on the data itself.

  a  the 60 most-used items (s05) and their missing share by day in the five pool books' trades; until what minute of
     the session each is missing (a warm-up window turns 'item missing' into a clock rule)
  b  is the photograph really taken at the TRIGGER and not at the fill? premium against trigger_ltp and entry
  c  a leak detector: for every item, how well does it separate winners from losers over ALL books' trades? An item
     that knew the future would stand far out
  d  the non-photograph columns of lab.trades(): which are known at the trigger, which only at the fill, which later
"""
import numpy as np
import pandas as pd
import rt
import lab

pd.set_option("display.width", 300); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 40)
df = lab.trades()
df = df[~df.family.isin(["account", "raw"])].reset_index(drop=True)
A = pd.read_csv("col_audit.csv").set_index("col")
U = pd.read_csv("item_usage.csv")
PI = pd.read_csv("parity_items.csv").set_index("item")
top = ["w_" + x for x in U.item.head(60)]
pool = df[df.book.isin(lab.LIVE_POOL)]
days = sorted(df.day.unique())
print("a. the 60 most-used items: missing share of the pool books' trades by day; last minute of the session at which the item is ever missing (all books);")
print("   share of variance between days; live-vs-replay rank correlation and 'same side of the median' on matched trades (s04)")
rows = []
for c in top:
    it = c[2:]
    r = {"item": it, "agents": int(U.set_index("item").agents[it]), "miss": round(float(pool[c].isna().mean()), 2)}
    md = pool.groupby("day")[c].apply(lambda s: s.isna().mean())
    for d in days:
        r[d[8:] + ("o" if d[5:7] == "10" else "n")] = int(round(100 * float(md.get(d, np.nan))))
    mm = df.loc[df[c].isna(), "w_mins_open"]
    r["missing_until_min"] = round(float(mm.quantile(0.98)), 0) if len(mm) > 20 else None
    r["between"] = A.between_share.get(c, np.nan)
    r["rank_corr"] = PI.rank_corr.get(it, np.nan)
    r["same_side"] = PI.same_side_of_median.get(it, np.nan) if it in PI.index else np.nan
    r["equal"] = PI.equal.get(it, np.nan) if it in PI.index else np.nan
    rows.append(r)
print(pd.DataFrame(rows).to_string(index=False))

print("\nb. the photograph's premium against the price at the trigger and at the fill (all books):")
x = df.dropna(subset=["w_premium", "trigger_ltp", "entry"])
print(f"   premium == trigger_ltp on {float((x.w_premium == x.trigger_ltp).mean()):.4f} of {len(x)} trades;  premium == entry on {float((x.w_premium == x.entry).mean()):.4f}; "
      f"fill after trigger: median {x.fill_delay_s.median():.2f} s, 99th pct {x.fill_delay_s.quantile(.99):.2f} s, max {x.fill_delay_s.max():.2f} s")
mo = (x.trigger_t + 19800) % 86400 / 60 - 555
print(f"   mins_open against the trigger clock: largest gap {float((x.w_mins_open - mo).abs().max()):.3f} min; against the fill clock: {float((x.w_mins_open - (x.sod_in / 60 - 555)).abs().max()):.3f} min")
y = df[df.book == "c20_9y"]
print(f"   fill-time columns do move with the outcome (c20_9y, 88 trades): corr(entry - trigger_ltp, ret_pct) {float(np.corrcoef((y.entry - y.trigger_ltp), y.ret_pct)[0, 1]):+.3f}; "
      f"corr(fill_delay_s, ret_pct) {float(np.corrcoef(y.fill_delay_s, y.ret_pct)[0, 1]):+.3f}")
allb = df.dropna(subset=["entry", "trigger_ltp", "ret_pct"])
slip = (allb.entry - allb.trigger_ltp) / allb.trigger_ltp * 100
print(f"   all books: corr(fill slip %, ret_pct) {float(np.corrcoef(slip, allb.ret_pct)[0, 1]):+.3f}; winners' share when the fill is above the trigger price {float(allb.win[slip > 0].mean()):.3f} (n {int((slip > 0).sum())}), "
      f"at it {float(allb.win[slip == 0].mean()):.3f} (n {int((slip == 0).sum())}), below it {float(allb.win[slip < 0].mean()):.3f} (n {int((slip < 0).sum())})")

# part c (the leak detector) is in s15c_auc.py

print("\nd. columns of lab.trades() that are not photograph items:")
print("   known at the TRIGGER : day, expiry_day, book, family, key, strike, rr, expiry, trigger_t, why, ep_type, trigger_ltp, dte_in, and every w_* item")
print("   known only at the FILL (up to 3 s later; up to 10 s with the late-look rule): entry, t_in, time_in, sod_in, delta_in, iv_in, entry_bid, entry_ask, fill_delay_s, fill_slip, fut_in, spot_in, late_entry, lots, qty")
print("   the FUTURE: exit, t_out, time_out, ret_pct, ret_pct_mid, pnl_rs, pnl_pts, win, reason, hold_s, peak_pts, worst_pts, exit_bid, exit_ask, fut_out, stale_exit")
d = df.dropna(subset=["w_delta", "delta_in"])
print(f"   delta_in against the photograph's delta: equal on {float((d.w_delta == d.delta_in).mean()):.3f}; |difference| > 0.02 on {float(((d.w_delta - d.delta_in).abs() > 0.02).mean()):.3f}; "
      f"photograph |delta| >= 0.52 but fill |delta| < 0.52 (or the reverse) on {float(((d.w_delta.abs() >= 0.52) != (d.delta_in.abs() >= 0.52)).mean()):.3f} of {len(d)} trades")
print("   books whose name ends in #cf (counterfactuals):", int(df.book.str.endswith("#cf").sum()))
