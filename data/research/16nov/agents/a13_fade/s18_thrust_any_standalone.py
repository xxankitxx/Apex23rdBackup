"""s18: the any-day thrust entries (s08/s09 books) as their own all-in accounts, by day type, and pooled on normal days
without a gate. Shows why "the thrust book makes money on its own" does not become "the account makes more"."""
import os
import pickle

import common as C
from common import lab

HERE = os.path.dirname(os.path.abspath(__file__))
extra = pickle.load(open(os.path.join(HERE, "thr_extra.pkl"), "rb"))
import datetime as dt


def day_of(trig):
    return dt.datetime.fromtimestamp(trig, dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")


for b in ["ts_mix", "th_mix"]:
    res = lab.account(members=[b], extra=extra)
    by = {"expiry": [], "d1": [], "far": []}
    n = {"expiry": 0, "d1": 0, "far": 0}
    w = {"expiry": 0, "d1": 0, "far": 0}
    for d, r in res.items():
        by[C.daytype(d)].append(r["ret_day_pct"])
        n[C.daytype(d)] += r["n"]
        w[C.daytype(d)] += r["wins"]
    print(f"{b} alone as an all-in account: " + "; ".join(f"{k}: {len(v)} days, {n[k]} trades, {w[k]} winners, sum of day % {sum(v):+.1f}, days up {sum(x > 0 for x in v)}" for k, v in by.items()))
    print("    by day:", {d[5:]: round(r["ret_day_pct"], 1) for d, r in sorted(res.items())})

print()
C.acct("pool + ts_mix on normal days (no idle gate)", ["ts_mix"], lambda w, t, trig, taken: C.daytype(day_of(trig)) != "expiry", extra=extra)
C.acct("pool + th_mix on normal days (no idle gate)", ["th_mix"], lambda w, t, trig, taken: C.daytype(day_of(trig)) != "expiry", extra=extra)
C.acct("pool + ts_mix on far days (no idle gate)", ["ts_mix"], lambda w, t, trig, taken: C.daytype(day_of(trig)) == "far", extra=extra)
C.acct("pool + ts_mix, idle >= 60, all sessions (sister twin only)", ["ts_mix"], lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= 60, extra=extra)
C.acct("pool + ts_mix + th_mix, idle >= 60, far days only", ["ts_mix", "th_mix"],
       lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= 60 and C.daytype(day_of(trig)) == "far", extra=extra)
