"""s14: the final table. The real classes' trades (s13: lab.play_class on lab.fast_days()) for every book:
trades, sessions, winners, mean trade, the all-in day-sum, the day-sum without the best day, the split by day type,
the split by what the live account was doing at the entry, and the live account with the book pooled BEHIND the five
c20 books (lab.to_sim + lab.account + lab.compare, the brief's test) and as a tier-2 filler with take-over.

    py -3.13 -B s14_final.py ch_break ch_quiet rm_net st_turn gr_range
"""
import os
import pickle
import sys

import numpy as np

import common as C
import twin as TW
from common import lab

PLAY = os.path.join(C.HERE, "play")


def load(book):
    out, missing = {}, []
    for day in C.DAYS:
        p = os.path.join(PLAY, f"{book}_{day}.pkl")
        if os.path.exists(p):
            with open(p, "rb") as fh:
                out[day] = pickle.load(fh)
        elif book == "gr_range" and C.dte(C.load(day)) > 1:
            out[day] = []                                # by construction: this book trades only with dte <= 1
        else:
            missing.append(day)
    return out, missing


def idle_split(by_day):
    base = TW.base()
    a = dict(n=0, s=0.0, w=0)
    b = dict(n=0, s=0.0, w=0)
    for day, tr in by_day.items():
        live = base[day]["trades"]
        for t in tr:
            ts = t["t_open"] + t["i_in"] - 1                      # the signal second
            g = b if any(x["trigger_t"] <= ts < x["t_out"] for x in live) else a
            g["n"] += 1; g["s"] += t["ret"]; g["w"] += t["ret"] > 0
    return a, b


if __name__ == "__main__":
    for book in sys.argv[1:]:
        by_day, missing = load(book)
        print(f"\n=== {book} (class a17_books.{book}; lab.play_class) ===")
        if missing:
            print(f"   NOT RUN on: {', '.join(missing)}")
        s = TW.stats(by_day)
        sn = TW.stats({d: t for d, t in by_day.items() if d not in C.EXPIRY})
        se = TW.stats({d: t for d, t in by_day.items() if d in C.EXPIRY})
        print(TW.line(book, s))
        print(f"   sum of trade % {s['sum_trades']:+.1f}; normal days: {sn['trades']} trades, day-sum {sn['day_sum']:+.1f}, w/o best {sn['wo_best']:+.1f}, "
              f"up/down {sn['days_up']}/{sn['days_down']}; expiry days: {se['trades']} trades, day-sum {se['day_sum']:+.1f}, up/down {se['days_up']}/{se['days_down']}")
        print("   by day: " + " ".join(f"{d[5:]}{v:+.0f}" for d, v in s["by_day"].items()))
        a, b = idle_split(by_day)
        print(f"   entered while the live account was FLAT: {a['n']} trades, {a['w']} winners, sum {a['s']:+.1f} %, mean {a['s'] / max(a['n'], 1):+.2f} % | "
              f"while it HELD a trade: {b['n']} trades, {b['w']} winners, sum {b['s']:+.1f} %, mean {b['s'] / max(b['n'], 1):+.2f} %")
        if not s["trades"]:
            continue
        # the brief's test, with lab.to_sim itself
        extra = {d: {book: lab.to_sim(d, tr)} for d, tr in by_day.items() if tr}
        res = lab.account(members=lab.LIVE_POOL + [book], extra=extra)
        ps = lab.summary(res)
        pc = lab.compare(res, TW.base(), show=False)
        print(TW.pline(ps, pc, ps["owners"].get(book, 0)))
        print(f"      pooled account: days up {ps['days_up']}/{ps['days']}, worst day {ps['worst_day']:+.1f}, trades {ps['trades']}, winners {ps['winners']}, losers {ps['losers']}")
        fs_, fc, took, over = TW.pooled_filler(by_day, name=book)
        print(TW.pline(fs_, fc, took, "as a FILLER with take-over  ", over))
