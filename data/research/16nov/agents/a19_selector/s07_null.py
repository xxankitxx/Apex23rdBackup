"""s07: is the selector's choice of cells better than a RANDOM choice of the same size?
Null: on each day, among the (book, cell) pairs of the 25 non-c20 candidates whose record is long enough to be judged
(PASS or FAIL), admit the same NUMBER of pairs as the selector passed, drawn at random. The c20 books trade as today.
If the real selector is not clearly above this null, its verdicts carry no information for the account.

    py -3.13 -B s07_null.py S1 60          (cells S1 or S4, number of random draws)
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel
from sel import lab

HERE = os.path.dirname(os.path.abspath(__file__))
S = {"S1": ("exp", "tod"), "S2": ("exp", "er"), "S4": ("exp", "tod", "er")}
CAND = sel.C20 + sel.REPS

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "S1"
    n_draw = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    cells = S[which]
    t0 = time.time()
    base = sel.account2(sel.C20)
    bsum = lab.summary(base)["sum_pct"]
    real = sel.run(CAND, cells, sel.T1, "add", "book")
    rsum = lab.summary(real)["sum_pct"]
    reps = set(sel.REPS)
    judged, npass = {}, {}
    for day in sel.DAYS:
        V = sel.verdicts(day, cells, sel.T1, "book")
        j = sorted(k for k, v in V.items() if k[0] in reps and v is not None)
        judged[day] = j
        npass[day] = sum(1 for k in j if V[k] is True)
    print(f"cells {which}{cells}: judged pairs by day {[len(judged[d]) for d in sel.DAYS]}, passed {[npass[d] for d in sel.DAYS]}")
    rnd = random.Random(19)
    sums, better = [], []
    for i in range(n_draw):
        pick = {day: set(rnd.sample(judged[day], npass[day])) for day in sel.DAYS}

        def adm(day):
            P = pick[day]

            def admit(trig, m, t, taken, books):
                if m["book"] in sel.C20:
                    return None
                return None if (m["book"], sel.cell(cells, day, t)) in P else "not drawn"
            return admit
        r = sel.account2(CAND, adm)
        s = lab.summary(r)["sum_pct"]
        sums.append(s)
        better.append(sum(r[d]["ret_day_pct"] > base[d]["ret_day_pct"] + 1e-9 for d in sel.DAYS) - sum(r[d]["ret_day_pct"] < base[d]["ret_day_pct"] - 1e-9 for d in sel.DAYS))
    sums.sort()
    n = len(sums)
    mean = sum(sums) / n
    sd = (sum((x - mean) ** 2 for x in sums) / (n - 1)) ** 0.5
    p = (1 + sum(x >= rsum - 1e-9 for x in sums)) / (n + 1)
    out = {"cells": which, "baseline": bsum, "selector": rsum, "selector_diff": round(rsum - bsum, 1), "n_draw": n, "null_mean_diff": round(mean - bsum, 1),
           "null_sd": round(sd, 1), "null_min_diff": round(sums[0] - bsum, 1), "null_q25_diff": round(sums[n // 4] - bsum, 1),
           "null_median_diff": round(sums[n // 2] - bsum, 1), "null_q75_diff": round(sums[(3 * n) // 4] - bsum, 1), "null_max_diff": round(sums[-1] - bsum, 1),
           "p_selector_vs_null": round(p, 3), "null_share_above_baseline": round(sum(x > bsum for x in sums) / n, 3)}
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(HERE, f"s07_null_{which}.json"), "w"), indent=1)
    print(f"{time.time() - t0:.0f} s")
