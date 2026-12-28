"""E1 and E8: my own timing of the per-pass handoff, and the first frame after a restart on real closed trades.

The stand-in engine is the one the doc210 checks build (observation()), widened to 150 option rows as their benchmark
does. No feed, no tape, no shared memory, no second process. Day files under data/paper are only read.
"""
import os
import sys
import time

import _env

_env.private("frames")
import numpy as np  # noqa: E402
import orjson  # noqa: E402
from research.audits.doc210 import live_bridge as ring  # noqa: E402
from research.audits.doc210.test_live_session import observation  # noqa: E402


def engine():
    e = observation()
    e.key = {"NIFTY|FUT": 0, "NIFTY|SPOT": 151}
    e.spot_id = 151
    e.domino.eq_ids = np.arange(152, 202)
    e.domino.eq_w = np.full(50, .02)
    e.opts, e.greek = [], {}
    for j in range(150):
        i = j + 1
        strike, side = 23200 + (j // 2) * 50, ("CE", "PE")[j % 2]
        key = f"NIFTY|OPT|{e.w0}|{strike}|{side}"
        e.key[key] = i
        e.opts.append(dict(key=key, id=i, expiry=e.w0, strike=strike, rr=side, week=0))
        e.greek[i] = dict(vega=10., gamma=.02, delta=.62 if side == "CE" else -.38, iv=12.7, theta_min=-.21)
    snap = e.ctx["entry_snap"]
    snap[3:151] = snap[2]
    e.ctx["pred"].cur = {(o["strike"], j % 2): dict(edge=1., edge_cal=2.) for j, o in enumerate(e.opts)}
    return e


e = engine()
snap = e.ctx["entry_snap"]
print(f"shared buffer {ring.SIZE} bytes = {ring.SIZE / 2**20:.1f} MiB | quote table {snap.nbytes} bytes "
      f"({len(snap)} rows x {snap.dtype.itemsize}) | books in the engine {len(e.books)}")
buf = bytearray(ring.SIZE)
w = ring.Producer(buf)
w.send(e)
assert not w.paused, w.detail
_, n0, s0 = ring.FRAME.unpack_from(buf, ring.HEADER)
ring.put(buf, ring.TAIL, w.seq)
tracked = sorted(w.capture.refs)
print(f"books watched each pass {len(tracked)} | first frame: text {n0} bytes + table {s0} bytes")
room = ring.STRIDE - ring.FRAME.size - s0
print(f"room for text in one slot {room} bytes")
times, sizes = [], []
for j in range(1200):
    if j % 3 == 0:
        e.last_greeks += .3
    t = time.perf_counter_ns()
    w.send(e)
    times.append((time.perf_counter_ns() - t) / 1e6)
    slot = buf[ring.SLOT_MAP + (w.seq - 1) % ring.SLOTS]
    sizes.append(ring.FRAME.unpack_from(buf, ring.HEADER + slot * ring.STRIDE)[1])
    ring.put(buf, ring.TAIL, w.seq)
assert not w.paused and w.seq == 1201
print("E1 my 1200 sends, ms p50 / p95 / p99 / max:", np.round(np.percentile(times, [50, 95, 99, 100]), 3),
      "| text bytes a pass, quiet / with Greeks:", min(sizes), "/", max(sizes), "| table bytes a pass:", s0)

# E8: a restart late in the day. Real closed trades of the watched books, as the day file holds them.
for day in sys.argv[1:]:
    path = os.path.join(_env.ROOT, "data", "paper", day + ".json")
    books = orjson.loads(open(path, "rb").read())
    e2 = engine()
    have, rows = 0, []
    for name in tracked:
        trades = (books.get(name) or {}).get("trades") or []
        e2.books[name].trades = list(trades)
        have += bool(trades)
        rows += [(t.get("t_out") or 0, len(ring.dumps(ring._fields(t, ring.ORDER))) + 1) for t in trades]
    w2 = ring.Producer(bytearray(ring.HEADER + 2 * ring.STRIDE))
    w2.send(e2)
    rows.sort()
    total = sum(b for _, b in rows)
    used, cross = n0, None
    for k, (t_out, b) in enumerate(rows, 1):
        used += b
        if used > room:
            cross = (k, time.strftime("%H:%M", time.gmtime(t_out + 19800)) if t_out > 1e9 else str(t_out))
            break
    print(f"E8 {day}: watched books with trades {have}, closed trades {len(rows)}, their text {total} bytes "
          f"(mean {total // max(1, len(rows))}) -> first frame after an end-of-day restart: "
          f"{'REFUSED, ' + ring.ERROR[ring.get(w2.buf, ring.FAULT)] + ' (' + w2.detail + ')' if w2.paused else 'accepted'}"
          f" | no longer fits from trade {cross[0]} closed {cross[1]}" if cross else
          f"E8 {day}: watched books with trades {have}, closed trades {len(rows)}, their text {total} bytes -> "
          f"{'REFUSED ' + w2.detail if w2.paused else 'accepted'}")
