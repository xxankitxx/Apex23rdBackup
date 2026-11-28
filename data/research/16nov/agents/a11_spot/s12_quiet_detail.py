"""s12: the quiet-retest admission in detail: thresholds in the account, the added trades (size of wins and losses,
hold, clock, day), the c20 trades it displaced, and the shuffle test at each threshold."""
import sys, json
from harness import *
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
book = "spot_dc12_t12"
print("thresholds in the account (book behind the live pool):")
for x in (0.8, 0.9, 1.0):
    row, r = run([book], {book: (lambda w, trig, taken, x=x: w["rv_ratio"] < x)})
    print(fmt(f"t12 | rv_ratio < {x}", row))
    add = [t for d in r for t in r[d]["trades"] if t["src"] == book]
    print(f"     added win rate {row['add_W'] / max(row['add_n'], 1):.2f}; account win rate {row['W'] / row['trades']:.3f} (base 0.524); account losers {row['L']} (base 49), winners {row['W']} (base 54)")
    o = lab.veto_test(lambda rr, x=x: (rr["w_rv_ratio"] >= x), books=[book], n_perm=5000, show=False)
    print(f"     own-trade shuffle: blocks {o['blocked']} (L {o['blocked_losers']} W {o['blocked_winners']}, sum {o['blocked_sum_ret']:+.1f}) kept {o['kept']} win {o['kept_win_rate']} mean {o['kept_mean_ret']} p {o['p_shuffle']}")

row, r = run([book], {book: lambda w, trig, taken: w["rv_ratio"] < 1.0})
b = base()
add = [(d, t) for d in r for t in r[d]["trades"] if t["src"] == book]
a = pd.DataFrame([{"day": d[5:], "sod": sod(t["trigger_t"]), "ret": t["ret_pct"], "pnl": t["pnl_rs"], "hold_min": (t["t_out"] - t["t_in"]) / 60, "rr": t["rr"],
                   "reason": str(t["reason"])[:5]} for d, t in add])
print(f"\nadded trades: {len(a)}; winners {int((a.ret > 0).sum())} avg {a[a.ret > 0].ret.mean():+.2f} %, losers {int((a.ret <= 0).sum())} avg {a[a.ret <= 0].ret.mean():+.2f} %, "
      f"worst {a.ret.min():+.1f} %, best {a.ret.max():+.1f} %, median hold {a.hold_min.median():.1f} min, total hold {a.hold_min.sum():.0f} min over 13 days")
a["clock"] = np.where(a.sod < 11.5 * 3600, "1_morning", np.where(a.sod < 13.5 * 3600, "2_midday", "3_afternoon"))
print(a.groupby("clock").agg(n=("ret", "size"), win=("ret", lambda v: (v > 0).mean()), mean=("ret", "mean"), sum=("ret", "sum")).round(2).to_string())
print(a.groupby("day").agg(n=("ret", "size"), win=("ret", lambda v: (v > 0).mean()), sum=("ret", "sum")).round(2).T.to_string())
print(a.groupby("rr").agg(n=("ret", "size"), win=("ret", lambda v: (v > 0).mean()), mean=("ret", "mean"), sum=("ret", "sum")).round(2).to_string())
print(a.reason.value_counts().to_dict())
new_keys = {(d, t["src"], t["t_in"]) for d in r for t in r[d]["trades"]}
print("\nc20 trades displaced:")
for d in b:
    for t in b[d]["trades"]:
        if (d, t["src"], t["t_in"]) not in new_keys:
            print(f"   {d[5:]} {t['src']} {t['time_in']} ret {t['ret_pct']:+.1f} %")
old_keys = {(d, t["src"], t["t_in"]) for d in b for t in b[d]["trades"]}
print("c20 trades gained (taken now, not before):")
for d in r:
    for t in r[d]["trades"]:
        if t["src"] != book and (d, t["src"], t["t_in"]) not in old_keys:
            print(f"   {d[5:]} {t['src']} {t['time_in']} ret {t['ret_pct']:+.1f} %")
print("\nday table: base -> new")
for d in r:
    print(f"   {d[5:]}  base {b[d]['ret_day_pct']:+7.1f} ({b[d]['n']:2d} tr)  new {r[d]['ret_day_pct']:+7.1f} ({r[d]['n']:2d} tr, {sum(1 for t in r[d]['trades'] if t['src'] == book):2d} retest)")
