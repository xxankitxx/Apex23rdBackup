"""One day's Nifty futures packets (['p', received, ltp, high, low, volume, exchange second, previous close, ...] a line, taken from the
tape by doc194/09_work/futticks.py) put through the feed's own rule for late prices (feed_core.py px_ok), then read every half second:
what the engine would have published. Writes the small json day195.mjs and pair.mjs read.   py -3.13 -B fut_day.py EXTRACT DAY OUT"""
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import json, sys
from datetime import datetime
raw, day, out = sys.argv[1:4]
T0 = datetime.fromisoformat(day + "T00:00:00+05:30").timestamp()
FROM, TO = 33300, 55800                       # 09:15 to 15:30
ev = []
for line in open(raw, encoding="utf-8"):
    if line[:4] == '["p"':
        r = json.loads(line)
        ev.append((r[1], *[float(x) for x in r[2:8]]))           # received, ltp, high, low, volume, exchange second, previous close
ev.sort(key=lambda e: e[0])
at, i, h, recv = [], 0, None, 0
n = dict(late_kept=0, refused=0, ahead=0, old=0, never_seen=0)
last_i = 0
for k in range(2 * (TO - FROM)):
    t = T0 + FROM + k / 2 + .25
    while i < len(ev) and ev[i][0] <= t:
        rt, ltp, hi, lo, ttq, ltt, prev = ev[i]; i += 1
        if ltt < T0 + 32400: continue
        recv = rt
        if h is None or not ltt < h[5] - 2.0:            # feed_core.py px_ok
            n["late_kept"] += h is not None and ltt < h[5]
            h = [ltp, hi, lo, prev, max(ttq, h[4] if h else 0), ltt]
        else:
            n["refused"] += 1
            h[4] = max(h[4], ttq)
    n["never_seen"] += max(0, i - last_i - 1); last_i = i          # arrived and replaced between two publications
    if h is None: at.append(None); continue
    ago = round(t - h[5], 2); n["ahead"] += ago < 0; n["old"] += ago > 5
    at.append([h[0], h[1], h[2], h[3], h[4], ago, round(t - recv, 2)])
json.dump({"day": day, "from": FROM, "at": at}, open(out, "w"), separators=(",", ":"))
print(day, "packets", len(ev), "| half seconds", len(at), n, "| bytes", os.path.getsize(out))
