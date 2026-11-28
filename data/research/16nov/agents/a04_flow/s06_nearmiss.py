"""s06: the near-misses of s03 / s04, taken all the way to the live account.

For each candidate veto: lab.veto_test on c20_9y (the bench's own shuffle), the same on every sibling and twin, the
live account with the veto on all five pool books (lab.account + lab.compare, day by day), the account without its
best day, and a walk-forward reading: the veto's effect on the first 7 sessions against the last 6.
"""
import time

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import D, lab

pd.set_option("display.width", 280)
pd.set_option("display.max_rows", 500)
t0 = time.time()
DR = ("DRAIN-SLOW", "DRAIN-FAST", "PULLED")
C = [
    ("A pcr_chg30 moved WITH the trade", 'w["pcr_chg30"] * d > 0', lambda w, t: w["pcr_chg30"] * D(t) > 0),
    ("B fut opposing side draining on qty AND orders", 'w["fut_opp_q"] in DRAIN and w["fut_opp_o"] in DRAIN', lambda w, t: w["fut_opp_q"] in DR and w["fut_opp_o"] in DR),
    ("C fut opposing side REFILLING on qty AND orders", 'w["fut_opp_q"] == "REFILLING" and w["fut_opp_o"] == "REFILLING"',
     lambda w, t: w["fut_opp_q"] == "REFILLING" and w["fut_opp_o"] == "REFILLING"),
    ("D opt_imb_chg30 < 0.004 on a non-expiry day", 'w["opt_imb_chg30"] < 0.004 and not w["expiry_day"]', lambda w, t: w["opt_imb_chg30"] < 0.004 and not w["expiry_day"]),
    ("E with_vol_share60 > 0.83", 'w["with_vol_share60"] > 0.83', lambda w, t: w["with_vol_share60"] > 0.83),
    ("F with_vol_share300 > 0.63", 'w["with_vol_share300"] > 0.63', lambda w, t: w["with_vol_share300"] > 0.63),
    ("G with_vol_share300 > 0.69", 'w["with_vol_share300"] > 0.69', lambda w, t: w["with_vol_share300"] > 0.69),
    ("H kyle_lambda > 0.00234", 'w["kyle_lambda"] > 0.00234', lambda w, t: w["kyle_lambda"] > 0.00234),
    ("I absorb60 > 1.2e8", 'w["absorb60"] > 1.2e8', lambda w, t: w["absorb60"] > 1.2e8),
    ("J fut fresh positions AGAINST (16 Nov's signature)", 'SHORT-BUILD for a call / LONG-BUILD for a put',
     lambda w, t: (w["fut_buildup"] == "SHORT-BUILD" and D(t) > 0) or (w["fut_buildup"] == "LONG-BUILD" and D(t) < 0)),
    ("K fut_buildup_with False (16 Nov's signature)", 'w["fut_buildup_with"] is False', lambda w, t: w["fut_buildup_with"] is False),
    ("L pcr_chg30 with AND with_vol_share300 > 0.5", 'w["pcr_chg30"] * d > 0 and w["with_vol_share300"] > 0.5',
     lambda w, t: w["pcr_chg30"] * D(t) > 0 and w["with_vol_share300"] > 0.5),
]
BOOKS = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "c20_9e", "c20_9h", "tp_c20_9y", "st15_c20_9y", "fx_c20_9y", "pm_c20_9y"]
RW = {b: F.rows(b) for b in BOOKS}
FR = {b: F.frame(RW[b]) for b in BOOKS}
base = F.base()
sb = lab.summary(base)
first7, last6 = lab.DISCOVERY[:7], lab.DISCOVERY[7:]
print("baseline:", sb["sum_pct"], "w/o best", sb["sum_without_best_day"], "first 7 sessions", round(sum(base[d]["ret_day_pct"] for d in first7), 1),
      "last 6", round(sum(base[d]["ret_day_pct"] for d in last6), 1))
rows = []
for name, expr, blk in C:
    print(f"\n=== {name}:  block when {expr} ===")
    m = F.mask(blk, RW["c20_9y"])
    st = F.veto_stats(FR["c20_9y"], m)
    fy = FR["c20_9y"]
    bd = fy[m].groupby("day").ret_pct.agg(["size", "sum"]).round(1)
    print(f"c20_9y: blocks {st['blk']} of {st['n']} ({st['blk_w']} W, {st['blk_l']} L, sum {st['blk_sum']:+.1f}, mean {st['blk_mean']:+.2f}) on {st['days']} days, "
          f"shuffle p {st['p']:.3f}; kept mean {st['kept_mean']:+.2f}")
    print("   blocked by day (n, sum):", "  ".join(f"{d[5:]} {int(r['size'])}:{r['sum']:+.0f}" for d, r in bd.iterrows()))
    days_help = int((bd["sum"] < 0).sum())
    print(f"   days on which the blocked trades lost in sum: {days_help} of {len(bd)}")
    line = []
    for b in BOOKS[1:]:
        s2 = F.veto_stats(FR[b], F.mask(blk, RW[b]), n_perm=3000)
        line.append(f"{b} {s2['blk']}:{s2['blk_w']}W:{s2['blk_sum']:+.0f} p{s2['p']:.2f}")
    print("   siblings / twins (blocked:winners:sum, shuffle p): " + ";  ".join(line))
    res = F.acct(blk)
    s = lab.summary(res)
    c = lab.compare(res, base, show=False)
    f7 = sum(res[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in first7)
    l6 = sum(res[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in last6)
    print(f"   ACCOUNT: sum {s['sum_pct']:+.1f} ({c['sum_diff']:+.1f} vs live), w/o best day {s['sum_without_best_day']:+.1f} (live {sb['sum_without_best_day']:+.1f}), "
          f"days up {s['days_up']}/13, trades {s['trades']} (W {s['winners']}, L {s['losers']}; live 103: 54, 49), worst day {s['worst_day']:+.1f}")
    print(f"   better on {c['better']} days, worse on {c['worse']}, same on {c['same']}; sign-flip p {c['p_signflip']:.3f}; first 7 sessions {f7:+.1f}, last 6 {l6:+.1f}")
    print("   diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items()))
    rows.append({"cand": name, "blk": st["blk"], "W": st["blk_w"], "L": st["blk_l"], "sum": st["blk_sum"], "days": st["days"], "p": st["p"],
                 "acct": s["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p_sf": c["p_signflip"],
                 "first7": round(f7, 1), "last6": round(l6, 1), "trades": s["trades"], "aW": s["winners"], "aL": s["losers"]})
    print(f"   [{time.time() - t0:.0f}s]", flush=True)
T = pd.DataFrame(rows)
print()
print(T.to_string())
T.to_csv("s06_nearmiss.csv", index=False)
