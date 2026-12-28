"""How much processor time does the SHADOW 24 worker need per engine frame? (docs/211-213 timed only the sender.)
Flat market, no signals, no trades: the cheapest frame there is. Same fixture and environment as
research/audits/doc210/benchmark_handoff.py (150 option rows); data folder inside research/audit213/engine; port 9481."""
import os, sys, time, tempfile
from datetime import datetime
from pathlib import Path
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
tmp = tempfile.mkdtemp(prefix="wl_", dir=ROOT + "/research/audit213/engine")
data = Path(tmp) / "doc210" / "measurement"
os.environ.update(APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"), APEX_PORT="9481",
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
import numpy as np
from apex import config as C
from apex.engine_main import Engine
from research.audits.doc210 import live_bridge as ring
from research.audits.doc210.test_live_session import observation
from research.audits.doc210.live_session import Comparison

e = observation()
e.key = {"NIFTY|FUT": 0, "NIFTY|SPOT": 151}
e.spot_id = 151
e.domino.eq_ids = np.arange(152, 202); e.domino.eq_w = np.full(50, .02)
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
buf = bytearray(ring.HEADER + ring.STRIDE * 2)
writer = ring.Producer(buf)
t = e.now_s
comparison, wall, cpu = None, [], []
N = 300
for j in range(N):
    t += 0.1
    e.now_s = e.ctx["now_s"] = t
    e.now_dt = e.ctx["now_dt"] = datetime.fromtimestamp(t, C.IST)
    e._shadow24_time = int(t * 1e9)
    snap["recv_ns"] = int(t * 1e9) - 123456789
    snap["ltt"] = t - .25
    e.ctx["options"] = Engine.option_rows(e, snap)
    e.ctx["by_key"] = {o["key"]: o for o in e.ctx["options"]}
    e.ctx["by_id"] = {o["id"]: o for o in e.ctx["options"]}
    if j % 3 == 0:
        e.last_greeks += .3
    writer.send(e)
    if writer.paused:
        raise SystemExit("sender stopped: " + writer.detail)
    w0, c0 = time.perf_counter(), time.process_time()
    packet = ring.read_one(buf)
    if comparison is None:
        comparison = Comparison(packet[1])
    comparison.update(*packet)
    wall.append((time.perf_counter() - w0) * 1000); cpu.append((time.process_time() - c0) * 1000)
w, c = np.array(wall[5:]), np.array(cpu[5:])
print(f"{N} frames, {len(e.ctx['options'])} option rows, {len(comparison.money)} pairs")
print("worker ms per frame (wall) p50/p95/max:", np.round(np.percentile(w, [50, 95, 100]), 2))
print("worker CPU ms per frame mean:", round(float(c.mean()), 2),
      "-> share of one core at 10 frames a second: %.0f %%" % (c.mean() / 100 * 100))
slow = [(i + 5, round(float(x), 1)) for i, x in enumerate(w) if x > 50]
print("mean wall ms:", round(float(w.mean()), 2), "| frames over 50 ms:", len(slow), "of", len(w), "| first ten (frame, ms):", slow[:10])
print("gaps between slow frames:", [b[0] - a[0] for a, b in zip(slow, slow[1:])][:20])
