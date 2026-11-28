"""s13: the real strategy classes (a17_books.py) stepped through the discovery fastlab sessions with lab.play_class
(BUY at the next second's ask, SELL at the next second's bid, forced flat as the adapter, no buy in a data blackout).
One LiveDay is built per session and every named book is played on it. Trades are saved per book and session.

    py -3.13 -B s13_play.py ch_break,rm_net 0 2      # books, sessions [0, 2) of lab.fast_days()
"""
import os
import pickle
import sys
import time

import numpy as np

import a17_books as BK
import common as C
from common import FL, lab

OUT = os.path.join(C.HERE, "play")


def finish(D, dte, tr):
    kix = {int(k): j for j, k in enumerate(D["K"])}
    for t in tr:
        t["dte"], t["expiry"], t["t_open"] = dte, D["expiry"], D["t_open"]
        j, cc = kix[int(t["K"])], 0 if t["side"] == "CE" else 1
        t["bidpath"] = FL._ffill0(D["opt"][t["i_in"]:t["i_out"] + 1, j, cc, 0].astype(float)).astype(np.float32)
    return tr


if __name__ == "__main__":
    books = sys.argv[1].split(",")
    a, b = int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(OUT, exist_ok=True)
    for day in C.DAYS[a:b]:
        t0 = time.time()
        D = C.load(day)
        L = FL.live_day(D)
        t1 = time.time()
        dte = C.dte(D)
        for bk in books:
            t2 = time.time()
            tr = finish(D, dte, lab.play_class(D, L, BK.BOOKS[bk]))
            with open(os.path.join(OUT, f"{bk}_{day}.pkl"), "wb") as fh:
                pickle.dump(tr, fh)
            print(f"{day} {bk:<9s} trades {len(tr):2d}  day {lab.day_pct(tr):+7.1f} %  "
                  + " ".join(f"{t['t_in']}{t['side'][0]}{t['ret']:+.0f}" for t in tr) + f"  [{time.time() - t2:.0f} s]", flush=True)
        print(f"   {day}: LiveDay {t1 - t0:.0f} s, total {time.time() - t0:.0f} s", flush=True)
