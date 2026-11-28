"""s15: is the idle gate just the clock? The engine's thrust books behind the live pool under a time-of-day gate
instead of (or with) the idle gate. 12 variants."""
import common as C
from common import lab

THR = ["thr_sis", "thr_hw"]
n = 0
for lo in (120, 150, 180, 210, 240):
    C.acct(f"thrust only after {9 + (15 + lo) // 60:02d}:{(15 + lo) % 60:02d} (no idle gate)", THR, lambda w, t, trig, taken, lo=lo: C.mins_open(trig) >= lo)
    n += 1
for lo, hi in ((150, 300), (165, 330), (135, 285)):
    C.acct(f"thrust {lo}-{hi} min after the open (no idle gate)", THR, lambda w, t, trig, taken, lo=lo, hi=hi: lo <= C.mins_open(trig) < hi)
    n += 1
for idle, lo in ((30, 150), (30, 120), (45, 120), (60, 120)):
    C.acct(f"idle>={idle} and after {lo} min", THR, lambda w, t, trig, taken, idle=idle, lo=lo: C.idle_min(w, trig, taken) >= idle and C.mins_open(trig) >= lo)
    n += 1
# the idle gate measured on the c20 pool's TRIGGERS instead of the account's exits: no pool book fired in the last N minutes
B = lab.books_by_day()
import bisect
TR = {}
for d in lab.DISCOVERY:
    xs = sorted(float(t.get("trigger_t") or t["t_in"]) for b in lab.LIVE_POOL for t in (B[d].get(b) or {}).get("trades") or [])
    TR[d] = xs


def quiet_pool(nmin):
    def f(w, t, trig, taken):
        import datetime as dt
        day = dt.datetime.fromtimestamp(trig, dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
        xs = TR[day]
        i = bisect.bisect_left(xs, trig)
        last = xs[i - 1] if i > 0 else C.open_ts(trig)
        return (trig - last) / 60.0 >= nmin
    return f


for nmin in (45, 60, 75, 90, 120):
    C.acct(f"no c20 pool trigger in the last {nmin} min", THR, quiet_pool(nmin))
    n += 1
print("variants:", n)
