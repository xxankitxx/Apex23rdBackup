"""Which baseline trades 'limit 1 % lower, 60 s, else skip' misses, and which days make its result. py -3.13 -I missed.py"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim; from sim import *
ts = load(); sim.DAYS[:] = json.load(open(os.path.join(H, "days.json"))); v = ("limit", 1, 60, 0)
for ex in ("own", "rec"):
    b = account(ts, V[0], ex); o = account(ts, v, ex); m = []
    for d in sim.DAYS:
        for r in b[d]:
            if play(r["t"], v, START, ex) is None: m.append((round(play(r["t"], V[0], START, ex)["ret"], 1), d, r["t"].time_in, r["t"].book))
    print(ex, len(m), sorted(m, reverse=True)[:6], sorted(m)[:6])
    x = sorted(((score(o)["f"][d] / score(b)["f"][d], d) for d in sim.DAYS)); print("worst", [(d, f"x{a:.2f}") for a, d in x[:4]], "best", [(d, f"x{a:.2f}") for a, d in x[-4:]])
    big = sorted(((r["ret"], d, r["t"].time_in, r["t"].book, r["bb"]) for d in sim.DAYS for r in b[d]), reverse=True)[:3]; print("largest baseline", big)
im = sum(1 for t in ts if (e := entry(t, v)) and e[1] is None); print("bought at once because the ask had already fallen 1 %:", im, "of", len(ts))
q = [r["q"] for d in sim.DAYS for r in account(ts, V[0], "rec")[d]]; print("qty max", max(q))
