"""s15: what a take-over does to a breakout filler. For each book (the real classes' trades, s13) pooled as a tier-2
filler behind the five c20 books: the trades the account held when a c20 trigger took the account over: their result
at the take-over second (the bid one second later) against what the same trade made when the book ran it to its own
exit, and what the c20 trade that took over went on to make.

    py -3.13 -B s15_takeover.py ch_break ch_quiet rm_net
"""
import sys

import numpy as np

import s14_final as S14
import twin as TW
from common import lab
from apex.conductor import account_sim as sim
from apex.engine import rules as _rules

B = lab.books_by_day()
regs = dict(_rules.register_rules())
for book in sys.argv[1:]:
    by_day, _ = S14.load(book)
    ms = lab._members(lab.LIVE_POOL + [{"book": book, "tier": 2}])
    order = {m["book"]: i for i, m in enumerate(ms)}
    rows = []
    for day in sorted(B):
        tr = by_day.get(day) or []
        if not tr:
            continue
        st = TW.to_sim(tr)
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        books[book] = {"trades": st}
        paths = {(s_["key"], int(s_["t_in"])): (int(s_["t_in"]), t["bidpath"], t["ret"]) for t, s_ in zip(tr, st)}

        def price_at(h, when, paths=paths):
            p = paths.get((h.get("key"), int(h["t_in"])))
            if p is None:
                return None
            k = int(when - p[0]) + 1
            seg = p[1][min(max(k, 0), len(p[1]) - 1):]
            seg = seg[np.isfinite(seg) & (seg > 0)]
            return float(seg[0]) if len(seg) else None
        res = sim.simulate_day(day, books, ms, order, reg=regs, price_at=price_at)
        tk = res["trades"]
        for n, h in enumerate(tk):
            if h.get("takeover"):
                own = paths[(h["key"], int(h["t_in"]))][2]
                nxt = tk[n + 1]["ret_pct"] if n + 1 < len(tk) else float("nan")
                rows.append((day, h["ret_pct"], own, nxt, (h["t_out"] - h["t_in"]) / 60.0))
    a = np.array([[r[1], r[2], r[3], r[4]] for r in rows], float)
    print(f"\n=== {book}: {len(rows)} take-overs ===")
    if len(rows):
        print(f"   the filler trade AT the take-over: mean {a[:, 0].mean():+.2f} %, {int((a[:, 0] < 0).sum())} of {len(a)} under water, sum {a[:, 0].sum():+.1f} %")
        print(f"   the same trades run to the book's own exit: mean {a[:, 1].mean():+.2f} %, sum {a[:, 1].sum():+.1f} %")
        print(f"   the c20 trade that took over: mean {np.nanmean(a[:, 2]):+.2f} %, sum {np.nansum(a[:, 2]):+.1f} %; minutes the filler was held: median {np.median(a[:, 3]):.1f}")
        for r in rows:
            print(f"      {r[0]}  at take-over {r[1]:+6.1f}   own exit {r[2]:+6.1f}   the c20 trade {r[3]:+6.1f}   held {r[4]:5.1f} min")
