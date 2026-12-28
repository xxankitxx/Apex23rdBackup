"""Audit 213 / bridge. The live start as the engine will see it, with the REAL worker.
Timeline copied from the 24 Dec engine log: the first completed step comes about 4 s after the engine
says "starting in live mode" (Link is created just before that line), then 10 steps a second.
The fake engine is ChatGPT's fixture scaled to the live registry (as e2). Port 9487, private data folder.
usage: python e3_start_race.py <tag> [real|nobeat]   (nobeat: the 12 s heartbeat rule is switched off in
this script only, to see what the ring does next)"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
tag = sys.argv[1]
mode = "nobeat"
data = HERE / "run" / "doc210" / ("e3_" + tag)
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, "D:/ApexOptions")
os.chdir("D:/ApexOptions")
import numpy as np
import psutil
from apex import config
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation

reg = json.loads(Path("D:/ApexOptions/data/instruments.json").read_bytes())
items = reg["items"]
opts = [it for it in items if it["kind"] == "opt"]
eqs = [it for it in items if it["kind"] == "eq"]
now = config.now_ist()
e = observation(now.timestamp())
e.day = now.date().isoformat()
e.key = {it["key"]: it["id"] for it in items}
e.spot_id, e.fut_id = e.key.get("NIFTY|SPOT"), e.key.get("NIFTY|FUT")
e.domino.eq_ids = np.array([it["id"] for it in eqs])
e.domino.eq_w = np.full(len(eqs), 1.0 / len(eqs))
e.opts = [dict(key=it["key"], id=it["id"], expiry=it["expiry"], strike=it["strike"],
               rr=it.get("right") or it["key"][-2:], week=0) for it in opts]
e.w0 = e.ctx["w0"] = min(it["expiry"] for it in opts)
e.greek = {it["id"]: dict(iv=12.7, delta=.5, theta_min=-.21, vega=10.1, gamma=.0213) for it in opts}
snap = e.ctx["entry_snap"]
ids = np.array([it["id"] for it in opts])
snap["ltp"][ids], snap["bid"][ids], snap["ask"][ids] = 100., 99., 101.
snap["ltp"][e.fut_id], snap["bid"][e.fut_id], snap["ask"][e.fut_id] = 25005., 25004., 25006.
snap["ltp"][e.spot_id] = 25000.


def stamp():
    t = config.now_ist().timestamp()
    e.now_s = e.ctx["now_s"] = t
    e.now_dt = e.ctx["now_dt"] = datetime.fromtimestamp(t, config.IST)
    e._shadow24_time = int(t * 1e9)
    e._shadow24_quote_time = e._shadow24_time + 123456
    snap["recv_ns"] = e._shadow24_time - 123456789
    snap["ltt"] = t - .25


said = []
link = B.Link(config, lambda m: (said.append(m), print(f"  ENGINE LOG at {time.monotonic() - born:5.1f} s: {m}", flush=True)))
born = time.monotonic()
if mode == "nobeat":
    link.birth = time.monotonic_ns() + 10**13
print(f"{mode}: worker started. Steps begin 4.0 s later, 10 a second (the 24 Dec engine log timing).", flush=True)
host = psutil.Process(link.proc.pid)
beat = first_read = first_done = None
peak = 0
cpu_marks = []


def worker_cpu():
    total = 0.
    for p in [host] + host.children(recursive=True):
        try:
            if "python" in p.name().lower():
                ct = p.cpu_times()
                total += ct.user + ct.system
        except psutil.Error:
            pass
    return total


try:
    while not B.get(link.buf, B.HEART):
        if link.proc.poll() is not None:
            raise SystemExit("worker died before its first heartbeat")
        time.sleep(0.05)
    ready = time.monotonic() - born
    print(f"  worker ready (first heartbeat) at {ready:.1f} s, CPU {worker_cpu():.1f} s. Now 10 steps a second.", flush=True)
    i = 0
    t_start = time.monotonic()
    last = (t_start, 0, worker_cpu())
    rows = []
    while time.monotonic() - t_start < 40 and not link.paused:
        t0 = time.perf_counter()
        stamp()
        if i % 5 in (0, 2):
            e.last_greeks = e.now_s
        link.after_step(e, True, t0)
        i += 1
        tail = B.get(link.buf, B.TAIL)
        peak = max(peak, link.seq - tail)
        nowm = time.monotonic()
        if nowm - last[0] >= 2.0:
            cpu = worker_cpu()
            rows.append((nowm - t_start, link.seq, tail, link.seq - tail, tail - last[1], cpu - last[2]))
            print(f"  t+{nowm - t_start:4.1f} s sent {link.seq:4d} read {tail:4d} waiting {link.seq - tail:3d} | last 2 s: "
                  f"{tail - last[1]:3d} frames read, worker CPU {cpu - last[2]:.2f} s"
                  + (f" = {1e3 * (cpu - last[2]) / (tail - last[1]):.0f} ms CPU a frame" if tail > last[1] else ""), flush=True)
            last = (nowm, tail, cpu)
        time.sleep(max(0.1 - (time.perf_counter() - t0), 0.005))
    done = [r for r in rows if r[0] > 6]
    fr = sum(r[4] for r in done); cp = sum(r[5] for r in done)
    print(f"RESULT paced: sent {link.seq}, read {B.get(link.buf, B.TAIL)}, most waiting {peak}, paused {link.paused} "
          f"({B.ERROR.get(B.get(link.buf, B.FAULT))}); after the first 6 s: {fr} frames, worker CPU {cp:.2f} s = "
          f"{1e3 * cp / max(fr, 1):.0f} ms CPU a frame, {fr / max(done[-1][0] - 6, 1e-9):.1f} frames a second read (10 offered)", flush=True)
finally:
    w = time.perf_counter()
    err = None
    try:
        link.close()
    except Exception as exc:
        err = f"{type(exc).__name__}: {exc}"
    print(f"close() took {time.perf_counter() - w:.2f} s wall, raised {err}, worker code {link.proc.returncode}", flush=True)
    cur = data / "shadow24_9487" / "current.txt"
    if cur.exists():
        rep = data / "shadow24_9487" / cur.read_text("ascii") / "comparison.json"
        if rep.exists():
            r = json.loads(rep.read_bytes())
            print("final report: status", r.get("status"), "| steps", r.get("steps"), "| sent", r.get("sent"), "| consumed", r.get("consumed"),
                  "| issues", r.get("issues"), "| max_capture_us", r.get("max_capture_us"), flush=True)
        err_file = rep.parent / "worker_error.txt"
        if err_file.exists():
            print("worker_error.txt last line:", err_file.read_text("utf-8").strip().splitlines()[-1], flush=True)
