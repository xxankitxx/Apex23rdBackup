"""Audit 213 (worker): feed constructed frames to the REAL Shadow 24 worker and measure it.

No feed, tape, engine loop, gateway or broker. The driver stands in for the engine: it builds an
engine-like object from ChatGPT's own fixtures (test_isolated.fixture / context), enlarged to the live
shape (84 options, 150 forecast edges, the full 512-row quote table, every configured book), and hands
each frame to live_bridge.Link.after_step exactly as engine_main does. The worker is started by
Link itself with the production command line. APEX_PORT must be 9488 (folder data/shadow24_9488).

usage: py -3.13 -B drive.py [--frames N] [--rate HZ] [--burst N] [--idle S] [--hook] [--busy] [--tag NAME]
"""
import argparse
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = Path(r"D:\ApexOptions")
LIVE_DATA = ROOT / "data"

ap = argparse.ArgumentParser()
ap.add_argument("--frames", type=int, default=300)
ap.add_argument("--rate", type=float, default=10.0)
ap.add_argument("--burst", type=int, default=0)
ap.add_argument("--idle", type=float, default=0.0)
ap.add_argument("--flood", type=int, default=0, help="frames sent as fast as the worker takes them: memory trend")
ap.add_argument("--hook", action="store_true")
ap.add_argument("--race", action="store_true", help="step from the moment the worker is started, as the engine does")
ap.add_argument("--suspend", type=float, default=0.0, help="race mode: hold the worker suspended this long from its start (a slow start, constructed)")
ap.add_argument("--stall", type=float, default=0.0, help="hold the worker suspended this long while frames keep coming (a starved worker, constructed)")
ap.add_argument("--t0", default="11:00", help="market clock of the first frame, HH:MM")
ap.add_argument("--jump", default="", help="after the paced frames, 30 more frames from this clock time, HH:MM")
ap.add_argument("--encode-only", action="store_true", help="time the sender alone, no worker is started")
ap.add_argument("--copy", action="store_true", help="use the patched copy in fixcopy/ for both sides")
ap.add_argument("--lock", type=float, default=0.0, help="hold comparison.json open for reading this long across a save")
ap.add_argument("--busy", action="store_true", help="member books carry a fresh proposal on every frame")
ap.add_argument("--tag", default="run")
ap.add_argument("--orphan", action="store_true", help="never close: the caller kills this driver")
a = ap.parse_args()

assert os.environ.get("APEX_PORT") == "9488", "run with APEX_PORT=9488"
for k in list(os.environ):
    if k.startswith("APEX_") and k != "APEX_PORT":
        del os.environ[k]
priv = HERE / "doc210" / "drv"
os.environ.update(APEX_DATA=str(priv), APEX_RESEARCH=str(priv / "research"), APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
COPY = HERE / "fixcopy"
if a.copy:
    sys.path.insert(0, str(COPY))

from datetime import datetime
from types import SimpleNamespace as NS

import numpy as np
import psutil

from apex import config as C
from apex.engine.gen2 import Gen2
from apex.engine_main import Engine
from apex.table import ROW_DTYPE
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_isolated import fixture, context, proposal
from research.audits.doc210.rules import PROFILES

assert Path(C.DATA_DIR).resolve() == priv.resolve() and C.PORT == 9488

DAY = C.now_ist().date().isoformat()
EXP, EXP2 = "2026-12-29", "2027-01-05"
_h, _m = map(int, a.t0.split(":"))
T0 = datetime(2026, 12, 28, _h, _m, tzinfo=C.IST).timestamp()
assert DAY == "2026-12-28", DAY

KEYS, OPTS = {"NIFTY|FUT": 0}, []
i = 1
for week, exp in enumerate((EXP, EXP2)):
    for strike in range(24500, 25550, 50):          # 21 strikes x 2 rights x 2 expiries = 84 options
        for rr in ("CE", "PE"):
            key = f"NIFTY|OPT|{exp}|{strike}|{rr}"
            KEYS[key] = i
            OPTS.append(dict(key=key, id=i, strike=strike, expiry=exp, rr=rr, week=week))
            i += 1
SPOT_ID = i
KEYS["NIFTY|SPOT"] = i
EQ = list(range(i + 1, i + 51))                     # 50 equity rows, as in the live registry
for j in EQ:
    KEYS[f"EQ|{j}"] = j
N_USED = EQ[-1] + 1

rng = np.random.default_rng(213)
e, _ = fixture()
e.day = DAY
for b in e.books.values():
    b.day = DAY
for acc in e.shadow_conductors.values():
    acc.day = DAY
e.key, e.fut_id, e.spot_id, e.w0, e.reg_version = KEYS, 0, SPOT_ID, EXP, 1
e.opts = OPTS
e.domino = NS(eq_ids=np.array(EQ), eq_w=np.full(len(EQ), 1. / len(EQ)))
e.gates = []
snap = np.zeros(C.MAX_ROWS, dtype=ROW_DTYPE)
gen = Gen2()
pred = NS(now=T0, sig={}, line_out=.03, cur={})
state = dict(fut=25005.0)
members = sorted({m["book"] for acc in e.shadow_conductors.values() for m in acc.members})


def advance(n):
    t = state.get("t0", T0) + (n - state.get("n0", 0)) * 0.1
    state["fut"] += float(rng.normal(0, 0.6))
    fut = round(state["fut"] * 20) / 20
    ctx = context(t)
    snap["recv_ns"][:N_USED] = int(t * 1e9) - 40_000_000
    snap["ltt"][:N_USED] = t - .25
    snap["ltp"][0], snap["bid"][0], snap["ask"][0] = fut, fut - .5, fut + .5
    for o in OPTS:
        side = 1 if o["rr"] == "CE" else -1
        px = max(5.0, 100.0 + .5 * side * (fut - o["strike"]) + (20 if o["week"] else 0))
        px = round(px * 20) / 20
        k = o["id"]
        snap["ltp"][k], snap["bid"][k], snap["ask"][k] = px, px - .5, px + .5
    e.now_dt, e.now_s = ctx["now_dt"], t
    e._shadow24_time = int(t * 1e9)
    e.t = NS(c=lambda name: 0, now_ns=lambda: e._shadow24_time + 123456, last_torn=0)
    if n % 3 == 0:                                   # engine_main recomputes Greeks every 0.25 s
        e.last_greeks = t
        e.greek = {o["id"]: dict(delta=.5 if o["rr"] == "CE" else -.5, iv=12.7 + (n % 7) * .01, gamma=.0007,
                                 theta_min=-.21) for o in OPTS}
    if n % 10 == 0:                                  # forecast refresh once a second: 150 edges
        pred.now = t
        pred.cur = {(k, r): dict(edge=float(rng.normal()), edge_cal=float(rng.normal()))
                    for k in range(23000, 26750, 50) for r in (0, 1)}
    ctx.update(spot=fut - 5, spot_hi=fut + 15, spot_lo=fut - 25, kill=False, entry_snap=snap, gen2=gen, pred=pred,
               fut=fut, fut_mid=fut, fut_age=.05, fut_ltp=fut, step_gap=.1, w0=EXP, day=DAY, expiry=EXP,
               regime=dict(state="RANGE", dir=0), trend30=0.0, range5=12.0,
               domino=dict(dir=0, r15=0.0, z=0.1, sigma15=1.0, S_up=0.0, S_dn=0.0, S_up_nv=0.0, S_dn_nv=0.0))
    ctx["options"] = Engine.option_rows(e, snap)
    ctx["by_key"] = {o["key"]: o for o in ctx["options"]}
    ctx["by_id"] = {o["id"]: o for o in ctx["options"]}
    if a.busy:
        # Every pool member offers a fresh next-print request on each frame (worst case for the 16 accounts).
        call = OPTS[20]["key"] if OPTS[20]["rr"] == "CE" else OPTS[21]["key"]
        for name in members:
            pe = proposal(call)
            pe.update(t=t, key=call, id=KEYS[call], d=1, rr="CE", time=ctx["now_dt"].strftime("%H:%M:%S"))
            e.books[name].ctl["pending_entry"] = pe
    e.ctx = ctx


def cpu(p):
    c = p.cpu_times()
    return c.user + c.system


if a.encode_only:
    buf = bytearray(B.HEADER + B.STRIDE)
    sender = B.Producer(buf)
    enc, tot, sizes = [], [], []
    c0 = time.process_time()
    for k in range(600):
        advance(k)
        s0 = time.perf_counter_ns()
        sender.send(e)
        tot.append(time.perf_counter_ns() - s0)
        pkt = B.read_one(buf)
        sizes.append(len(B.dumps(pkt[1])) + len(pkt[2]))
        cap = B.Capture(); cap.__dict__.update(sender.capture.__dict__)
        s0 = time.perf_counter_ns()
        cap.encode(e)
        enc.append(time.perf_counter_ns() - s0)
    assert not sender.paused, sender.detail
    tot.sort(); enc.sort()
    print("sender alone, 600 frames, wall-clock ms: send median %.4f p99 %.4f max %.4f | encode-only median %.4f | "
          "frame bytes median %d | tracked books %d of %d" % (tot[300] / 1e6, tot[594] / 1e6, tot[-1] / 1e6, enc[300] / 1e6,
                                                         sorted(sizes)[300], len(sender.capture.tracked), len(e.books)))
    raise SystemExit(0)
out = dict(tag=a.tag, args=vars(a), cores=psutil.cpu_count(), started=time.strftime("%H:%M:%S"))
if a.hook:
    os.environ["AUDIT213_LOG"] = str(HERE / f"audit_{a.tag}")
    os.environ["PYTHONPATH"] = str(HERE / "hook")
# The live engine's own environment, which the worker inherits (run_apex.py 134-138, 1336-1340).
os.environ.update(APEX_DATA=str(LIVE_DATA), APEX_LAUNCH_MODE="live", APEX_SUMMIT_LIVE="entry_plan_pressure")
os.environ.pop("APEX_RESEARCH", None)
os.environ.pop("APEX_FAST", None)
logs = []
if a.copy:
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [os.environ.get("PYTHONPATH", "") if a.hook else "", str(ROOT)]))
    assert "fixcopy" in B.__file__, B.__file__
link = B.Link(NS(DATA_DIR=str(LIVE_DATA), PORT=9488, ROOT=str(COPY if a.copy else ROOT)), logs.append)
born = time.perf_counter()
try:
    host = psutil.Process(link.proc.pid)
    out["worker_pid"] = link.proc.pid
    out["shm"] = link.shm.name
    print("worker pid", link.proc.pid, "ring", link.shm.name, flush=True)
    if a.race:
        # The engine steps from the start. Does the worker reach its loop before the 12 s heartbeat allowance?
        t0 = time.perf_counter()
        first_beat = stopped = None
        n = 0
        frozen = [q for q in [host, *host.children(recursive=True)] if "python" in q.name().lower()] if a.suspend else []
        for q in frozen:
            q.suspend()
        while time.perf_counter() - t0 < 60:
            if frozen and time.perf_counter() - t0 >= a.suspend:
                for q in frozen:
                    q.resume()
                frozen = []
            advance(n)
            link.after_step(e, True, time.perf_counter())
            n += 1
            now = time.perf_counter() - t0
            if first_beat is None and B.get(link.buf, B.HEART):
                first_beat = round(now, 2)
            if stopped is None and link.paused:
                stopped = round(now, 2)
            if link.proc.poll() is not None or (first_beat is not None and (stopped is not None or now > first_beat + 4)):
                break
            time.sleep(max(0., t0 + n / a.rate - time.perf_counter()))
        try:
            link.proc.wait(timeout=20)
        except Exception:
            pass
        fault = B.get(link.buf, B.FAULT)
        out["race"] = dict(worker_first_heartbeat_s=first_beat, engine_stopped_comparing_at_s=stopped, fault=fault,
                           error=B.ERROR.get(fault), frames_sent=link.seq, consumed=B.get(link.buf, B.TAIL),
                           engine_log=logs, worker_exit=link.proc.poll())
        print("race", out["race"], flush=True)
        raise SystemExit(0)
    # 1. start-up: until the worker's first heartbeat (its loop is running)
    while not B.get(link.buf, B.HEART):
        if link.proc.poll() is not None:
            raise RuntimeError(f"worker exited {link.proc.returncode} before its loop")
        time.sleep(.02)
    procs = [host, *host.children(recursive=True)]
    w = max(procs, key=lambda p: p.memory_info().rss)
    out["startup"] = dict(wall_s=round(time.perf_counter() - born, 2), cpu_s=round(cpu(w), 2),
                          rss_mb=round(w.memory_info().rss / 2**20, 1), threads=w.num_threads(),
                          nice=str(w.nice()), cmdline=w.cmdline()[1:5], n_procs=len(procs))
    print("startup", out["startup"], flush=True)
    # 2. idle before the first frame
    if a.idle:
        c0, t0 = cpu(w), time.perf_counter()
        time.sleep(a.idle)
        out["idle_before"] = dict(wall_s=round(time.perf_counter() - t0, 2), cpu_s=round(cpu(w) - c0, 4))
        out["idle_before"]["cpu_pct_of_one_core"] = round(100 * out["idle_before"]["cpu_s"] / out["idle_before"]["wall_s"], 2)
        print("idle_before", out["idle_before"], flush=True)
    # 3. first frame: the worker builds its 171 books, 48 accounts and both suites
    advance(0)
    c0, t0 = cpu(w), time.perf_counter()
    link.after_step(e, True, time.perf_counter())
    assert link.seq == 1 and not link.paused, (link.detail, logs)
    while B.get(link.buf, B.TAIL) < 1:
        if link.proc.poll() is not None:
            raise RuntimeError("worker exited on the first frame")
        time.sleep(.01)
    time.sleep(.3)
    out["first_frame"] = dict(wall_s=round(time.perf_counter() - t0 - .3, 2), cpu_s=round(cpu(w) - c0, 2),
                              rss_mb=round(w.memory_info().rss / 2**20, 1))
    print("first_frame", out["first_frame"], flush=True)
    # 4. paced frames at the live rate
    n = 1
    if a.frames:
        c0, t0 = cpu(w), time.perf_counter()
        peak = 0
        send_ns = []
        send_cpu_ns = 0
        for k in range(a.frames):
            due = t0 + k / a.rate
            pause = due - time.perf_counter()
            if pause > 0:
                time.sleep(pause)
            advance(n)
            s, c = time.perf_counter_ns(), time.thread_time_ns()
            link.after_step(e, True, time.perf_counter())
            send_cpu_ns += time.thread_time_ns() - c
            send_ns.append(time.perf_counter_ns() - s)
            n += 1
            if link.paused:
                break
            peak = max(peak, link.seq - B.get(link.buf, B.TAIL))
        sent_wall = time.perf_counter() - t0
        while B.get(link.buf, B.TAIL) < link.seq and link.proc.poll() is None and not link.paused:
            time.sleep(.01)
        wall = time.perf_counter() - t0
        d = cpu(w) - c0
        send_ns.sort()
        out["paced"] = dict(frames=n - 1, rate_hz=a.rate, send_wall_s=round(sent_wall, 2), drain_wall_s=round(wall, 2),
                            worker_cpu_s=round(d, 3), cpu_ms_per_frame=round(1000 * d / max(1, a.frames), 3),
                            cpu_pct_of_one_core=round(100 * d / wall, 1), peak_backlog_frames=peak,
                            rss_mb=round(w.memory_info().rss / 2**20, 1), paused=link.paused,
                            sender_ms_median=round(send_ns[len(send_ns) // 2] / 1e6, 4),
                            sender_thread_cpu_ms_per_frame=round(send_cpu_ns / 1e6 / max(1, len(send_ns)), 4),
                            sender_ms_max=round(send_ns[-1] / 1e6, 4))
        print("paced", out["paced"], flush=True)
    def report_now():
        root = LIVE_DATA / "shadow24_9488"
        d = json.loads((root / (root / "current.txt").read_text("ascii") / "comparison.json").read_bytes())
        return {k: d.get(k) for k in ("status", "asof", "steps", "sent", "consumed", "gaps", "issues", "input_warning",
                                      "coverage", "comparable", "lag_ms")}
    if a.frames:
        time.sleep(.5)
        out["report_after_paced"] = report_now()
        print("report_after_paced", out["report_after_paced"], flush=True)
    if a.jump and not link.paused:
        h, m = map(int, a.jump.split(":"))
        state["t0"], state["n0"] = datetime(2026, 12, 28, h, m, tzinfo=C.IST).timestamp(), n
        for k in range(60):
            advance(n)
            link.after_step(e, True, time.perf_counter())
            n += 1
            time.sleep(.1)
        time.sleep(.5)
        out["report_after_jump"] = report_now()
        print("report_after_jump", out["report_after_jump"], flush=True)
    # 4a. the worker gets no CPU for a.stall seconds while the engine keeps stepping at the live rate
    if a.stall and not link.paused:
        env = w.environ()
        out["worker_env"] = {k: env.get(k) for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                                                     "APEX_LAUNCH_MODE", "APEX_SUMMIT_LIVE", "APEX_PORT")}
        out["worker_affinity_cpus"] = len(w.cpu_affinity())
        out["worker_ionice"] = str(w.ionice())
        print("worker env", out["worker_env"], "cpus", out["worker_affinity_cpus"], "ionice", out["worker_ionice"], flush=True)
        frozen = [q for q in [host, *host.children(recursive=True)] if "python" in q.name().lower()]
        for q in frozen:
            q.suspend()
        t0 = time.perf_counter()
        stopped = None
        step_ns = []
        while time.perf_counter() - t0 < a.stall:
            advance(n)
            s0 = time.perf_counter_ns()
            link.after_step(e, True, time.perf_counter())
            step_ns.append(time.perf_counter_ns() - s0)
            n += 1
            if stopped is None and link.paused:
                stopped = (round(time.perf_counter() - t0, 2), link.seq - B.get(link.buf, B.TAIL))
            time.sleep(max(0., t0 + len(step_ns) / a.rate - time.perf_counter()))
        for q in frozen:
            q.resume()
        try:
            link.proc.wait(timeout=30)
        except Exception:
            pass
        fault = B.get(link.buf, B.FAULT)
        tail_ns = sorted(step_ns[-20:])
        out["stall"] = dict(worker_suspended_s=a.stall, engine_stopped_comparing_at_s_and_backlog=stopped, fault=fault,
                            error=B.ERROR.get(fault), engine_log=logs[-1:], frames_sent=link.seq,
                            consumed=B.get(link.buf, B.TAIL), worker_exit=link.proc.poll(),
                            after_step_ms_once_stopped_median=round(tail_ns[len(tail_ns) // 2] / 1e6, 5),
                            report_on_disk=report_now())
        print("stall", out["stall"], flush=True)
    # 4b. a reader holds comparison.json open across one of the worker's 5-second saves
    if a.lock and not link.paused:
        root = LIVE_DATA / "shadow24_9488"
        token = (root / "current.txt").read_text("ascii")
        target = root / token / "comparison.json"
        m0 = target.stat().st_mtime_ns
        t0 = time.perf_counter()

        def step():
            global_n[0] += 1
            advance(global_n[0])
            link.after_step(e, True, time.perf_counter())
            time.sleep(.1)
        global_n = [n]
        while target.stat().st_mtime_ns == m0 and time.perf_counter() - t0 < 8:      # wait for a save
            step()
        saved = time.perf_counter()
        while time.perf_counter() - saved < 4.75:                                    # next save is due at +5 s
            step()
        held = open(target, "rb")            # an ordinary reader: Defender, the indexer, a backup, a browser
        h0 = time.perf_counter()
        while time.perf_counter() - h0 < a.lock:
            step()
        held.close()
        held_s = round(time.perf_counter() - h0, 2)
        for _ in range(25):
            if link.paused:
                break
            step()
        n = global_n[0] + 1
        try:
            link.proc.wait(timeout=5)
        except Exception:
            pass
        err = root / token / "worker_error.txt"
        fault = B.get(link.buf, B.FAULT)
        out["lock"] = dict(reader_held_s=held_s, engine_log=logs[-1:], fault=fault, error=B.ERROR.get(fault),
                           worker_exit=link.proc.poll(),
                           worker_error_tail=err.read_text(encoding="utf-8")[-260:] if err.exists() else None,
                           status_left_on_disk=json.loads(target.read_bytes())["status"],
                           files_left=sorted(q.name for q in (root / token).iterdir()))
        print("lock", out["lock"], flush=True)
    # 5. burst: how fast can the worker drain a backlog (its capacity)
    if a.burst and not link.paused:
        c0, t0 = cpu(w), time.perf_counter()
        for k in range(min(a.burst, B.SLOTS - 2)):
            advance(n)
            link.after_step(e, True, time.perf_counter())
            n += 1
        filled = time.perf_counter() - t0
        backlog = link.seq - B.get(link.buf, B.TAIL)
        while B.get(link.buf, B.TAIL) < link.seq and link.proc.poll() is None and not link.paused:
            time.sleep(.005)
        wall = time.perf_counter() - t0
        d = cpu(w) - c0
        k = min(a.burst, B.SLOTS - 2)
        out["burst"] = dict(frames=k, fill_wall_s=round(filled, 2), backlog_after_fill=backlog,
                            drain_wall_s=round(wall, 2), worker_cpu_s=round(d, 3),
                            cpu_ms_per_frame=round(1000 * d / k, 3),
                            frames_per_wall_s=round(k / wall, 1), frames_per_cpu_s=round(k / d, 1) if d else None,
                            paused=link.paused)
        print("burst", out["burst"], flush=True)
    # 5b. flood: many frames with back-pressure from the driver, to see the memory trend over a long session
    if a.flood and not link.paused:
        c0, t0 = cpu(w), time.perf_counter()
        samples = []
        for k in range(a.flood):
            while link.seq - B.get(link.buf, B.TAIL) >= 100 and link.proc.poll() is None:
                time.sleep(.002)
            advance(n)
            link.after_step(e, True, time.perf_counter())
            n += 1
            if link.paused:
                break
            if k % 250 == 0:
                samples.append((k, round(w.memory_info().rss / 2**20, 1), round(cpu(w) - c0, 2)))
                print("flood sample (frame, rss_mb, cpu_s)", samples[-1], flush=True)
        while B.get(link.buf, B.TAIL) < link.seq and link.proc.poll() is None and not link.paused:
            time.sleep(.005)
        wall = time.perf_counter() - t0
        d = cpu(w) - c0
        samples.append((k + 1, round(w.memory_info().rss / 2**20, 1), round(d, 2)))
        out["flood"] = dict(frames=k + 1, market_minutes=round((k + 1) / 600, 1), wall_s=round(wall, 1),
                            worker_cpu_s=round(d, 2), cpu_ms_per_frame=round(1000 * d / (k + 1), 3),
                            rss_mb_at_frame=samples, paused=link.paused)
        print("flood", out["flood"], flush=True)
    # 6. idle after frames (no frame for a.idle seconds)
    if a.idle and not link.paused:
        c0, t0 = cpu(w), time.perf_counter()
        io0 = w.io_counters()
        time.sleep(a.idle)
        io1 = w.io_counters()
        out["idle_after"] = dict(wall_s=round(time.perf_counter() - t0, 2), cpu_s=round(cpu(w) - c0, 4),
                                 write_calls=io1.write_count - io0.write_count,
                                 write_bytes=io1.write_bytes - io0.write_bytes, threads=w.num_threads(),
                                 nice=str(w.nice()))
        out["idle_after"]["cpu_pct_of_one_core"] = round(100 * out["idle_after"]["cpu_s"] / out["idle_after"]["wall_s"], 2)
        print("idle_after", out["idle_after"], flush=True)
    out["final"] = dict(sent=link.seq, consumed=B.get(link.buf, B.TAIL), fault=B.get(link.buf, B.FAULT),
                        paused=link.paused, detail=link.detail, logs=logs[-3:])
    if w.is_running() and link.proc.poll() is None:
        out["final"].update(rss_mb=round(w.memory_info().rss / 2**20, 1), total_cpu_s=round(cpu(w), 2),
                            io=w.io_counters()._asdict(), threads=w.num_threads())
    print("final", out["final"], flush=True)
    if a.orphan:
        (HERE / f"result_{a.tag}.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
        print("ORPHAN-READY driver", os.getpid(), "worker", w.pid, flush=True)
        time.sleep(600)
finally:
    if not a.orphan:
        t0 = time.perf_counter()
        link.close()
        out["close"] = dict(wall_s=round(time.perf_counter() - t0, 2), returncode=link.proc.returncode)
        try:
            from multiprocessing import shared_memory
            again = shared_memory.SharedMemory(name=out.get("shm", "none"), create=False, track=False)
            again.close()
            out["close"]["ring_released"] = False
        except FileNotFoundError:
            out["close"]["ring_released"] = True
        try:
            out["close"]["report"] = report_now()
        except Exception as exc:
            out["close"]["report"] = repr(exc)
        print("close", out["close"], flush=True)
        (HERE / f"result_{a.tag}.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
