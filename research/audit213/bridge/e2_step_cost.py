"""Audit 213 / bridge. CPU cost of Link.after_step on the calling (engine) thread.
The fake engine is ChatGPT's own fixture (test_live_session.observation) scaled to the LIVE registry:
option count, equity count read from data/instruments.json (read only); the quote table is the real
config.MAX_ROWS x ROW_DTYPE. No worker computation: TAIL and HEART are moved by this script outside
the timed call. Port 9487, private data folder. usage: python e2_step_cost.py [calls]"""
import ctypes
import gc
import json
import os
import subprocess
import sys
import time
from multiprocessing import shared_memory
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
data = HERE / "run" / "doc210" / "e2"                      # the fixtures want a parent folder named doc210
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
sys.path.insert(0, "D:/ApexOptions")
os.chdir("D:/ApexOptions")
import numpy as np
from apex import config
from apex.table import ROW_DTYPE
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation

reg = json.loads(Path("D:/ApexOptions/data/instruments.json").read_bytes())
items = reg["items"]
opts = [it for it in items if it["kind"] == "opt"]
eqs = [it for it in items if it["kind"] == "eq"]
print(f"live registry v{reg.get('version')}: {len(items)} instruments, {len(opts)} options, {len(eqs)} equities; "
      f"quote table {config.MAX_ROWS} rows x {ROW_DTYPE.itemsize} bytes = {config.MAX_ROWS * ROW_DTYPE.itemsize} bytes")

e = observation()
e.key = {it["key"]: it["id"] for it in items}
e.spot_id = e.key.get("NIFTY|SPOT")
e.fut_id = e.key.get("NIFTY|FUT")
e.domino.eq_ids = np.array([it["id"] for it in eqs])
e.domino.eq_w = np.full(len(eqs), 1.0 / max(len(eqs), 1))
e.opts = [dict(key=it["key"], id=it["id"], expiry=it["expiry"], strike=it["strike"],
               rr=it.get("right") or it["key"][-2:], week=0) for it in opts]
e.w0 = min(it["expiry"] for it in opts)
e.greek = {it["id"]: dict(iv=12.7 + i * 0.01, delta=.5, theta_min=-.21, vega=10.1, gamma=.0213)
           for i, it in enumerate(opts)}
near = [it for it in opts if it["expiry"] == e.w0]
e.ctx["pred"].cur = {(float(it["strike"]), i % 2): dict(edge=1.01, edge_cal=2.02, x=1., f=2., k=3.)
                      for i, it in enumerate(near)}
tracked_note = None

kernel = ctypes.WinDLL("kernel32")
kernel.GetCurrentThread.restype = ctypes.c_void_p
thread = kernel.GetCurrentThread()
kernel.QueryThreadCycleTime.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong))
_c = ctypes.c_ulonglong()


def cycles():
    kernel.QueryThreadCycleTime(thread, ctypes.byref(_c))
    return _c.value


# cycles per CPU-second of this thread, from a 1.5 s busy loop (thread_time ticks are 15.6 ms)
c0, t0 = cycles(), time.thread_time()
x = 0
while time.thread_time() - t0 < 1.5:
    for i in range(20000):
        x += i * i
per_s = (cycles() - c0) / (time.thread_time() - t0)
print(f"calibration: {per_s / 1e9:.3f} e9 thread cycles per CPU-second")

block = shared_memory.SharedMemory(create=True, size=B.SIZE)
idle = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"], stdin=subprocess.DEVNULL)
logs = []
try:
    link = object.__new__(B.Link)
    B.Producer.__init__(link, block.buf)
    B.initialize(link.buf)
    link.proc, link.birth, link.check_at, link.log = idle, time.monotonic_ns(), 0., logs.append
    scrub = np.zeros(8 << 20, dtype=np.uint8)                 # 8 MiB touched between calls: the engine's own work
    rows = {}
    for label, pause in (("back to back (caches warm)", 0.0), ("2 ms apart, 8 MiB touched between (caches cold)", 0.002)):
        n = N if not pause else min(N, 3000)
        wall, cyc, sizes, kinds = [], [], [], []
        gcs = []
        cb = lambda phase, info: gcs.append(1) if phase == "start" else None
        gc.callbacks.append(cb)
        cpu_in = 0
        for i in range(n):
            kind = "plain"
            if i % 5 in (0, 2):                                # Greeks every 0.25 s on a 0.1 s loop
                e.last_greeks += .25
                kind = "greeks"
            if i % 10 == 0:                                    # one forecast a second
                e.ctx["pred"].cur = dict(e.ctx["pred"].cur)
                e.ctx["pred"].now += 1.0
                kind = "greeks+forecast"
            if pause:
                scrub[::64] += 1
                time.sleep(pause)
            B.put(link.buf, B.HEART, time.monotonic_ns())      # the worker's part, not timed
            started = time.perf_counter()
            c1 = cycles()
            w1 = time.perf_counter_ns()
            link.after_step(e, True, started)
            w2 = time.perf_counter_ns()
            c2 = cycles()
            if link.paused:
                raise SystemExit(f"paused at call {i}: {B.ERROR[B.get(link.buf, B.FAULT)]} {link.detail}")
            loc = B.HEADER + link.slot * B.STRIDE
            _, a, b = B.FRAME.unpack_from(link.buf, loc)
            sizes.append((a, b))
            B.put(link.buf, B.TAIL, link.seq)                  # the worker's part, not timed
            wall.append((w2 - w1) / 1e3)
            cyc.append(c2 - c1)
            kinds.append(kind)
        gc.callbacks.remove(cb)
        cyc = np.array(cyc, dtype=float)
        wall = np.array(wall)
        cpu_us = cyc / per_s * 1e6
        print(f"\n{label}: {n} calls, GC runs inside {len(gcs)}")
        print(f"  first call: {wall[0]:.0f} us wall, {cpu_us[0]:.0f} us CPU, frame {sizes[0][0]} + {sizes[0][1]} bytes")
        for k in ("plain", "greeks", "greeks+forecast"):
            m = np.array([j for j, kk in enumerate(kinds) if kk == k and j > 0])
            sz = sorted({sizes[j][0] for j in m})
            print(f"  {k:16s} n={len(m):5d}  CPU us mean {cpu_us[m].mean():7.1f} p50 {np.percentile(cpu_us[m], 50):7.1f} "
                  f"p99 {np.percentile(cpu_us[m], 99):7.1f} max {cpu_us[m].max():8.1f} | wall us p50 {np.percentile(wall[m], 50):7.1f} "
                  f"p99 {np.percentile(wall[m], 99):8.1f} max {wall[m].max():9.1f} | json bytes {sz[0]}..{sz[-1]} + table {sizes[1][1]}")
        print(f"  ALL after the first: CPU mean {cpu_us[1:].mean():.1f} us a call = {cpu_us[1:].mean() * 10 / 1e4:.3f} % of one core at 10 steps a second; "
              f"total CPU {cpu_us[1:].sum() / 1e6:.3f} s over {n - 1} calls; wall max {wall[1:].max():.0f} us (wall-clock, ten other agents running)")
    # a paused link: what one call costs
    link.fail(1)
    c1 = cycles()
    for i in range(100000):
        link.after_step(e, True, 0.)
    c2 = cycles()
    print(f"\npaused link: {(c2 - c1) / per_s * 1e9 / 100000:.0f} ns CPU a call (the engine loop skips the call anyway); log lines so far {len(logs)}")
finally:
    idle.terminate()
    idle.wait(timeout=5)
    try:
        del link
    except NameError:
        pass
    block.close()
    block.unlink()
