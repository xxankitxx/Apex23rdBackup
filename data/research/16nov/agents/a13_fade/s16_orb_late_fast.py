"""s16: the LATE opening-range fade (the 14-15 Nov finalist orb_late: fade the first minute-end break of the 30-minute
opening range when it comes at or after 10:15 until 12:59, and the first break of the 60-minute range until 13:29;
normal days only, champion ladder) on the fastlab discovery sessions, and behind the live pool.
Rule copied from data/research/14nov/agents/opening/gen_orb_late.py + openlib.orb_breaks (re-typed here, read-only).
Also the subset the two-year history points at: breaks between 10:45 and 11:45."""
import os
import pickle
import sys

import numpy as np

import common as C
from common import lab
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "orb_late_fast.pkl")


def orb_breaks(fs, Nm, until_m):
    r = Nm * 60
    seg = fs[:r]
    seg = seg[np.isfinite(seg)]
    if len(seg) < r // 2:
        return []
    hi, lo = float(seg.max()), float(seg.min())
    for i in range(r + 59, until_m * 60, 60):
        f = fs[i]
        if f != f:
            continue
        if f > hi:
            return [(i, 1)]
        if f < lo:
            return [(i, -1)]
    return []


def signals(D):
    if D["dte0"]:
        return []
    out = []
    for Nm, until, mmin in ((30, 225, 60), (60, 255, 60)):
        for i, dirn in orb_breaks(D["fs"], Nm, until):
            if i // 60 >= mmin:
                out.append((i, "PE" if dirn == 1 else "CE", f"orb{Nm}"))
    return sorted(out)


if os.path.exists(OUT):
    S = pickle.load(open(OUT, "rb"))
else:
    S = {}
    for day in lab.fast_days():
        assert day in lab.DISCOVERY and day not in lab.SEALED
        D = FL.load_day(day)
        if D is None:
            continue
        sg = signals(D)
        with np.errstate(all="ignore"):
            tr = FL.run(D, sg)
            each = []                                   # every signal on its own (no "one position at a time" inside the book)
            for s in sg:
                each += FL.run(D, [s])
        for t in tr + each:
            t["t_in"], t["t_out"] = FL.hm(t["i_in"]), FL.hm(t["i_out"])
        S[day] = {"seq": tr, "each": each, "dte0": bool(D["dte0"])}
        print(day, "signals", [(FL.hm(i), s, g) for i, s, g in sg], "->", [(t["t_in"], t["side"], round(t["ret"], 1), t["why"]) for t in tr], flush=True)
    pickle.dump(S, open(OUT, "wb"))

allt = [t for d in S for t in S[d]["seq"]]
late = [t for t in allt if 90 <= t["i_in"] // 60 < 150]
for name, tr in (("all orb_late trades", allt), ("entered 10:45-11:45", late)):
    r = [t["ret"] for t in tr]
    print(f"{name}: {len(tr)} trades on {len(set(t['day'] for t in tr))} sessions, winners {sum(v > 0 for v in r)}, sum {sum(r):+.1f} %, "
          f"by day {dict((d[5:], round(sum(t['ret'] for t in tr if t['day'] == d), 1)) for d in sorted(set(t['day'] for t in tr)))}")

extra = {d: {"orb_late": lab.to_sim(d, S[d]["seq"]) if d in S else [],
             "orb_late_1045": lab.to_sim(d, [t for t in S[d]["seq"] if 90 <= t["i_in"] // 60 < 150]) if d in S else []} for d in lab.DISCOVERY}
print("\nbehind the live pool (12 fastlab sessions; 16 Nov has no fastlab day, so it is unchanged):")
C.acct("pool + orb_late", ["orb_late"], extra=extra)
C.acct("pool + orb_late entered 10:45-11:45", ["orb_late_1045"], extra=extra)
for n in (30, 60):
    C.acct(f"pool + orb_late, account idle >= {n} min", ["orb_late"], lambda w, t, trig, taken, n=n: C.idle_min(w, trig, taken) >= n, extra=extra)
