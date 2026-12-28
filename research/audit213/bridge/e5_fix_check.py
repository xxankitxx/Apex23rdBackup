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
mode = sys.argv[2] if len(sys.argv) > 2 else "real"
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



class FixedLink(B.Link):
    """Proposed replacement for live_bridge.Link.after_step lines 326-331 (see bridge.md F1)."""
    def after_step(self, eng, ok, started):
        if self.paused:
            return
        handoff = time.perf_counter_ns()
        beat = B.get(self.buf, B.HEART)
        if started >= self.check_at:
            self.check_at = started + 1.
            if self.proc.poll() is not None:
                self.fail(4)
            elif time.monotonic_ns() - (beat or self.birth) > (12_000_000_000 if beat else 300_000_000_000):
                self.fail(6)
        if not self.paused and not self.seq and not beat:
            eng.__dict__.pop("_shadow24_faults", None)
            return
        if not self.paused and not ok:
            if not self.seq and getattr(eng, "_start_fail", None) and eng.day is None and not eng.books:
                eng.__dict__.pop("_shadow24_faults", None)
                return
            self.fail(3)
        elif not self.paused:
            self.send(eng, int((started + .095) * 1e9), started=handoff)
        if self.paused:
            suffix = f" ({self.detail})" if self.detail else ""
            self.log("SHADOW 24 stopped comparing: " + B.ERROR[B.get(self.buf, B.FAULT)] + suffix)


said = []
link = FixedLink(config, lambda m: (said.append(m), print(f"  ENGINE LOG at {time.monotonic() - born:5.1f} s: {m}", flush=True)))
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
    time.sleep(4.0)
    i = 0
    stop_at = time.monotonic() + 200
    paused_at = None
    while time.monotonic() < stop_at:
        t0 = time.perf_counter()
        stamp()
        if i % 5 in (0, 2):
            e.last_greeks = e.now_s
        link.after_step(e, True, t0)
        i += 1
        age = time.monotonic() - born
        tail = B.get(link.buf, B.TAIL)
        if beat is None and B.get(link.buf, B.HEART):
            beat = age
            print(f"  first worker heartbeat at {age:.1f} s (worker CPU so far {worker_cpu():.1f} s)", flush=True)
        if first_read is None and tail >= 1:
            first_read = age
            print(f"  worker read frame 1 at {age:.1f} s", flush=True)
        if first_done is None and tail >= 2:
            first_done = age
            print(f"  worker finished frame 1 (built its 24 pairs) and read frame 2 at {age:.1f} s; "
                  f"frames waiting {link.seq - tail}; worker CPU so far {worker_cpu():.1f} s", flush=True)
            cpu_marks.append((age, tail, worker_cpu()))
        peak = max(peak, link.seq - tail)
        if link.paused:
            paused_at = age
            break
        if first_done is not None and link.seq - tail == 0 and len(cpu_marks) == 1 and age > first_done + 3:
            cpu_marks.append((age, tail, worker_cpu()))
        if len(cpu_marks) == 2 and age > cpu_marks[1][0] + 20:
            cpu_marks.append((age, tail, worker_cpu()))
            break
        time.sleep(max(0.1 - (time.perf_counter() - t0), 0.005))
    print(f"RESULT {mode}: steps offered {i}, frames sent {link.seq}, frames read {B.get(link.buf, B.TAIL)}, most frames waiting {peak}, "
          f"paused {link.paused} at {paused_at and round(paused_at, 1)} s, fault {B.ERROR.get(B.get(link.buf, B.FAULT))}, "
          f"first heartbeat {beat and round(beat, 1)} s, frame 1 read {first_read and round(first_read, 1)} s, "
          f"frame 2 read {first_done and round(first_done, 1)} s", flush=True)
    if len(cpu_marks) == 3:
        (a1, n1, c1), (a2, n2, c2) = cpu_marks[1], cpu_marks[2]
        print(f"steady state: {n2 - n1} frames in {a2 - a1:.1f} s wall, worker CPU {c2 - c1:.2f} s = "
              f"{1e3 * (c2 - c1) / max(n2 - n1, 1):.1f} ms CPU a frame (fabricated flat books: a floor, not live)", flush=True)
    if link.paused:
        time.sleep(3.0)
        print("  worker exit code after the stop:", link.proc.poll(), flush=True)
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
