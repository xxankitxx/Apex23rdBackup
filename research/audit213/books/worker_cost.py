"""Audit 213 / books: how much processor time does the new "Shadow 24" companion process need per engine step?
ChatGPT's own fixture (real 170 paper books, 16 pool accounts, 150 option rows), every book flat and no signal:
the cheapest case. Frames are 0.1 s of market time apart, as in the live loop. No feed, no engine, no tape; private
data folder; nothing written outside this folder."""
import os, sys, time
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__)); priv = os.path.join(HERE, "tmp", "doc210", "worker")
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_DATA=priv, APEX_RESEARCH=os.path.join(priv, "research"), APEX_PORT="9482", APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, ROOT)
import numpy as np, orjson
from apex.table import ROW_DTYPE
from research.audits.doc210.test_live_session import observation
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.live_session import Comparison
e = observation()
e.key = {"NIFTY|FUT": 0, "NIFTY|SPOT": 151}; e.spot_id = 151
e.domino.eq_ids = np.arange(152, 202); e.domino.eq_w = np.full(50, .02); e.opts, e.greek = [], {}
for j in range(150):                                    # the same 150 option rows as ChatGPT's benchmark_handoff.py
    i = j + 1; strike, side = 23200 + (j // 2) * 50, ("CE", "PE")[j % 2]; key = f"NIFTY|OPT|{e.w0}|{strike}|{side}"
    e.key[key] = i; e.opts.append(dict(key=key, id=i, expiry=e.w0, strike=strike, rr=side, week=0))
    e.greek[i] = dict(vega=10., gamma=.02, delta=.62 if side == "CE" else -.38, iv=12.7, theta_min=-.21)
snap = e.ctx["entry_snap"]; snap[3:151] = snap[2]; snap[151] = snap[0]
buf = bytearray(B.HEADER + B.STRIDE); w = B.Producer(buf); w.send(e)
if w.paused: raise SystemExit("capture stopped: " + w.detail)
seq, row, raw = B.read_one(buf); first = orjson.dumps(row); t0 = row["ctx"]["now_s"]; q0 = row["quote_ns"]
session = Comparison(row); wall, cpu = [], []; live = np.frombuffer(bytearray(raw), dtype=ROW_DTYPE).copy(); r0 = live["recv_ns"].copy()
N = 600
for i in range(1, N + 1):
    r = orjson.loads(first); step = (i - 1) * 100_000_000
    if i > 1:
        r.pop("initial", None); r.pop("registry", None); r["updates"] = {}
        if i % 3: r.pop("greek", None)
    r["ctx"]["now_s"] = t0 + step / 1e9; r["ctx"]["now_ns"] = int(t0 * 1e9) + step; r["quote_ns"] = q0 + step
    live["recv_ns"] = np.where(r0 > 0, r0 + step, 0); live["ltt"] = np.where(r0 > 0, t0 + step / 1e9 - .25, 0)
    a, c = time.perf_counter(), time.process_time()
    session.update(i, r, live.tobytes())
    wall.append((time.perf_counter() - a) * 1000); cpu.append((time.process_time() - c) * 1000)
print(f"{N} engine steps fed to the companion: pairs {len(session.money)}, control mismatches {len(session.mismatch)}, problems {session.problems}")
print("its work per step, ms: middle %.2f, 90th %.2f, worst %.2f | processor time for all %d steps %.0f ms = %.1f %% of one processor core at 10 steps a second"
      % (*np.percentile(wall[5:], [50, 90, 100]), N, sum(cpu), sum(cpu) / (N * 100) * 100))
import psutil
m = psutil.Process().memory_info()
print("memory held by this process after the run (the companion's modules, 170 books, 32+ accounts): %.0f MB working set, %.0f MB peak" % (m.rss / 2**20, getattr(m, "peak_wset", m.rss) / 2**20))
