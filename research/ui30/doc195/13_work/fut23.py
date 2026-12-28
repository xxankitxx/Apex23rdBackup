"""One day's Nifty futures packets (fut23.raw, taken from the tape) put through the feed's own rule for late prices, then read every
half second: what the engine would have published. Writes a small json for pair.mjs and day.mjs.  py -3.13 -B fut23.py RAW DAY OUT"""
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
    if line[:7] != '{"k":"p':
        continue
    r = json.loads(line); d = r["d"]
    if len(d) == 23 and d[0] == "4.1!58875":
        ev.append((r["t"] / 1e9, float(d[2]), float(d[3]), float(d[4]), float(d[14]), float(d[21]), float(d[22])))
ev.sort(key=lambda e: e[0])
at, i, h, recv, late, ahead, old = [], 0, None, 0, 0, 0, 0
for k in range(2 * (TO - FROM)):
    t = T0 + FROM + k / 2 + .25
    while i < len(ev) and ev[i][0] <= t:
        rt, ltp, hi, lo, ttq, ltt, prev = ev[i]; i += 1
        if ltt < T0 + 32400: continue
        recv = rt
        if h is None or not ltt < h[5] - 2.0:            # feed_core.py px_ok
            late += h is not None and ltt < h[5]
            h = [ltp, hi, lo, prev, max(ttq, h[4] if h else 0), ltt]
        else:
            h[4] = max(h[4], ttq)
    if h is None: at.append(None); continue
    ago = round(t - h[5], 2); ahead += ago < 0; old += ago > 5
    at.append([h[0], h[1], h[2], h[3], h[4], ago, round(t - recv, 2)])
json.dump({"day": day, "from": FROM, "at": at}, open(out, "w"), separators=(",", ":"))
print(day, "packets", len(ev), "| kept prices stamped before the one held", late, "| half seconds", len(at), "stamp ahead of the laptop's clock", ahead, "last trade over 5 s old", old, "| bytes", os.path.getsize(out))
