"""s09: neighbours of the two twin exits, at the ACCOUNT. A synthetic leader book = c20_9y's recorded trades with one
'sell earlier' rule replayed on the per-second bid (paths.pkl, s07/s08), placed FIRST in the live pool, exactly as a
twin would be. 16 Nov has no path: the leader's trade that day is c20_9y's, unchanged. The book's own next entry after
an earlier exit is not modelled (a real twin would re-arm); the rest of the pool is free to take the freed time.
Purpose: is +60 % (take-profit, expiry days) and 15 minutes (stall, normal days) a plateau or a lucky point?"""
import os
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s08_exit_sim as X

pd.set_option("display.width", 260)
pd.set_option("display.max_columns", 60)


def take_profit(T):
    def f(b, e, x):
        k = np.flatnonzero(b >= e * (1 + T))
        return int(k[0]) if len(k) else None
    return f


def leader(rule, only):
    """{day: {"x_lead": [trades]}}: c20_9y's trades with `rule` applied on days of type `only` ('expiry' / 'normal' / 'all')."""
    B = lab.books_by_day()
    out, n_ch = {}, 0
    for day in lab.DISCOVERY:
        exp = day in lab.EXPIRY
        use = only == "all" or (only == "expiry") == exp
        trs = []
        for t in B[day]["c20_9y"]["trades"]:
            t2 = dict(t)
            k = ("c20_9y", day, t["key"], int(round(t["t_in"])))
            if use and k in X.PATHS:
                new, kq, ch = X.apply(rule, X.PATHS[k])
                if ch:
                    t2["exit"] = round(t["entry"] * (1 + new / 100.0), 2)
                    t2["ret_pct"] = new
                    t2["t_out"] = t["t_in"] + kq
                    t2["reason"] = "RULE"
                    n_ch += 1
            trs.append(t2)
        out[day] = {"x_lead": trs}
    return out, n_ch


base = lab.account()
RUNS = [("stall 10 min", X.stall(600), "normal"), ("stall 15 min (= st15's rule)", X.stall(900), "normal"), ("stall 20 min", X.stall(1200), "normal"),
        ("under water at 15 min", X.underwater(900), "normal"), ("no +3% by 5 min", X.no_progress(300), "normal"),
        ("take-profit +40%", take_profit(0.40), "expiry"), ("take-profit +50%", take_profit(0.50), "expiry"),
        ("take-profit +60% (= tp's rule)", take_profit(0.60), "expiry"), ("take-profit +70%", take_profit(0.70), "expiry"),
        ("take-profit +80%", take_profit(0.80), "expiry"), ("take-profit +100%", take_profit(1.00), "expiry"),
        ("lock: +8% seen -> sell at entry", X.be_lock(0.08), "all"), ("hard stop -10%", X.hard_stop(0.10), "all")]
if len(sys.argv) > 2:
    RUNS = RUNS[int(sys.argv[1]):int(sys.argv[2])]
rows = []
for name, rule, only in RUNS:
    extra, n_ch = leader(rule, only)
    r = lab.account(members=["x_lead"] + lab.LIVE_POOL, extra=extra)
    s = lab.summary(r)
    c = lab.compare(r, base, show=False)
    rows.append({"leader = c20_9y with": name, "days": only, "trades_changed": n_ch, "sum": s["sum_pct"], "wo_best": s["sum_without_best_day"],
                 "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"],
                 "by_day": " ".join(f"{k[5:]}:{v:+.0f}" for k, v in c["by_day"].items() if abs(v) > 0.05)})
    print(rows[-1], flush=True)
print()
print(pd.DataFrame(rows).to_string(index=False))
