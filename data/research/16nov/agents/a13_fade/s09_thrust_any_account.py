"""s09: the thrust entry on EVERY session, in the account, behind the live pool, under the idle gate.

Books built here (simulator format, passed to lab.account as `extra`):
  ts_fast / th_fast : fastlab trades of s08 on the 12 fastlab sessions (no 16 Nov)
  ts_mix / th_mix   : the ENGINE's own thr_sis / thr_hw trades on the three sessions before expiry (26 Oct, 6 Nov,
                      16 Nov: more faithful, and 16 Nov exists only there) and the fastlab trades on the other ten.
First a fidelity check of fastlab against the engine on 26 Oct and 6 Nov."""
import os
import pickle

import common as C
from common import lab

HERE = os.path.dirname(os.path.abspath(__file__))
S = pickle.load(open(os.path.join(HERE, "thr_fast.pkl"), "rb"))
B = lab.books_by_day()
df = lab.trades()

print("fidelity: fastlab (vectorised) against the engine's book on the sessions before expiry")
for day in ["2026-10-26", "2026-11-06"]:
    for kind, book in (("sis", "thr_sis"), ("hw", "thr_hw")):
        e = df[(df.book == book) & (df.day == day)].sort_values("sod_in")
        f = S[day][kind]
        et = [x[:5] for x in e.time_in]
        ft = [t["t_in"] for t in f]
        same = len(set(et) & set(ft))
        print(f"  {day} {book}: engine {len(e)} trades sum {e.ret_pct.sum():+.1f} | fastlab {len(f)} trades sum {sum(t['ret'] for t in f):+.1f} | "
              f"same entry minute {same}")

extra = {}
for day in lab.DISCOVERY:
    extra[day] = {}
    for kind, book in (("sis", "thr_sis"), ("hw", "thr_hw")):
        fast = lab.to_sim(day, S[day][kind]) if day in S else []
        eng = (B[day].get(book) or {}).get("trades") or []
        extra[day]["t" + kind[0] + "_fast"] = fast
        extra[day]["t" + kind[0] + "_mix"] = eng if day in C.D1 else fast
pickle.dump(extra, open(os.path.join(HERE, "thr_extra.pkl"), "wb"))

print("\nown-book day sums (plain sum of trade %), mix books:")
for b in ["ts_mix", "th_mix"]:
    print(" ", b, {d[5:]: (len(extra[d][b]), round(sum(t["ret_pct"] for t in extra[d][b]))) for d in lab.DISCOVERY},
          "total", round(sum(t["ret_pct"] for d in lab.DISCOVERY for t in extra[d][b])),
          "n", sum(len(extra[d][b]) for d in lab.DISCOVERY), "winners", sum(t["ret_pct"] > 0 for d in lab.DISCOVERY for t in extra[d][b]))


def gate(n, days=None, lo=None, hi=None):
    def f(w, t, trig, taken):
        if C.idle_min(w, trig, taken) < n:
            return False
        m = C.mins_open(trig)
        if lo is not None and m < lo:
            return False
        if hi is not None and m >= hi:
            return False
        return True
    return f


def daygate(n, kind):
    """idle gate plus a day-type switch read from the calendar (known before the open)."""
    def f(w, t, trig, taken):
        import datetime as dt
        day = dt.datetime.fromtimestamp(trig, dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
        if kind != "all" and C.daytype(day) not in kind:
            return False
        return C.idle_min(w, trig, taken) >= n
    return f


NS = [0, 15, 30, 45, 60, 75, 90, 120, 150]
nvar = 0
for books in (["ts_mix"], ["th_mix"], ["ts_mix", "th_mix"], ["ts_fast"], ["th_fast"]):
    print(f"\n=== pool + {books}: idle threshold scan (all sessions)")
    for n in NS:
        C.acct(f"idle>={n}", books, gate(n), extra=extra, show_days=(n in (0, 60)))
        nvar += 1
print("\n=== by day type, both mix books, idle >= 60 and >= 45, 75")
for kind in (("far",), ("d1",), ("expiry",), ("far", "d1"), ("far", "expiry")):
    for n in (45, 60, 75):
        C.acct(f"idle>={n} on {'+'.join(kind)} days", ["ts_mix", "th_mix"], daygate(n, kind), extra=extra, show_days=(n == 60))
        nvar += 1
print("variants in this script:", nvar)

o = C.acct("FINAL CHECK idle>=60, ts_mix+th_mix", ["ts_mix", "th_mix"], gate(60), extra=extra)
for d, r in sorted(o["res"].items()):
    for t in r["trades"]:
        if t["src"] not in lab.LIVE_POOL:
            print(f"   {d[5:]} {C.daytype(d):6s} {t['src']:7s} {t['time_in']} -> {t['time_out']} {t['rr']} {int(t['strike'])} {t['ret_pct']:+6.1f} %  {t['reason']}")
print("\nlab.compare on that account (20,000 sign flips):")
lab.compare(o["res"], C.base())
lab.summary(o["res"], show=True)
