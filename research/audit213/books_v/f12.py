"""books_v: my own check of books-F1 (work on the engine's thread) and books-F2 (start race, no retry), and what a
session leaves behind (books-F5). Fake engine = ChatGPT's fixture (real books, real pool accounts). Private buffer,
data root in this folder, port 9521. No feed, no engine loop, no tape, no gateway."""
import os, sys, time, shutil, statistics, subprocess
from pathlib import Path
from types import SimpleNamespace as NS
HERE = Path(__file__).resolve().parent; ROOT = Path(r"D:\ApexOptions"); PORT = 9521
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
priv = HERE / "tmp" / "doc210" / "f12"
os.environ.update(APEX_DATA=str(priv), APEX_RESEARCH=str(priv / "research"), APEX_PORT=str(PORT), APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, str(ROOT))
import numpy as np, psutil
from multiprocessing import shared_memory
from apex import config as C
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
WHAT = sys.argv[1] if len(sys.argv) > 1 else "all"
psutil.cpu_percent(None)

def engine():
    t = C.now_ist(); e = observation(t.timestamp()); e.day = t.date().isoformat()
    e.key = {"NIFTY|FUT": 0, "NIFTY|SPOT": 151}; e.spot_id = 151
    e.domino.eq_ids = np.arange(152, 202); e.domino.eq_w = np.full(50, .02); e.opts, e.greek = [], {}
    for j in range(150):
        i = j + 1; strike, side = 23200 + (j // 2) * 50, ("CE", "PE")[j % 2]; key = f"NIFTY|OPT|{e.w0}|{strike}|{side}"
        e.key[key] = i; e.opts.append(dict(key=key, id=i, expiry=e.w0, strike=strike, rr=side, week=0))
        e.greek[i] = dict(vega=10., gamma=.02, delta=.62 if side == "CE" else -.38, iv=12.7, theta_min=-.21)
    snap = e.ctx["entry_snap"]; snap[3:151] = snap[2]
    e.ctx["pred"].cur = {(o["strike"], j % 2): dict(edge=1., edge_cal=2.) for j, o in enumerate(e.opts)}
    return e

def pct(v, q): v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))]

def cost():
    e = engine()
    print(f"fake engine: {len(e.books)} books, {len(e.shadow_conductors)} pool accounts, table rows {C.MAX_ROWS}")
    shm = shared_memory.SharedMemory(create=True, size=B.SIZE)
    try:
        buf = shm.buf; B.initialize(buf); p = B.Producer(buf); warm, sizes = [], []
        for i in range(3000):
            if i % 3 == 0: e.last_greeks += .3
            if i % 10 == 0: e.ctx["pred"].cur = e.ctx["pred"].cur.copy()
            started = time.perf_counter(); h = time.perf_counter_ns()
            p.send(e, int((started + .095) * 1e9), started=h); warm.append((time.perf_counter_ns() - h) / 1e6)
            assert not p.paused, (B.ERROR[B.get(buf, B.FAULT)], p.detail)
            _, n, size = B.FRAME.unpack_from(buf, B.HEADER + p.slot * B.STRIDE); sizes.append((n, size))
            assert B.read_one(buf) is not None           # the reader keeps up (not timed)
        n0, s0 = sizes[0]; rest = sizes[1:]
        print(f"first frame: {n0} bytes of book news + {s0} bytes of quotes")
        print(f"later frames: book news middle {statistics.median(n for n, _ in rest):.0f}, largest {max(n for n, _ in rest)} bytes; "
              f"quotes {rest[0][1]} bytes every frame -> copied each step about {(statistics.median(n for n, _ in rest) + rest[0][1]) / 1024:.0f} KB")
        w = warm[1:]
        print(f"reader keeps up, 2999 sends, ms on the caller's thread: middle {statistics.median(w):.3f}, 99th {pct(w, .99):.3f}, "
              f"worst {max(w):.3f} (first {warm[0]:.3f}) | machine {psutil.cpu_percent(None):.0f} % busy")
        del buf, p
    finally:
        shm.close(); shm.unlink()
    shm = shared_memory.SharedMemory(create=True, size=B.SIZE)
    try:
        buf = shm.buf; B.initialize(buf); p = B.Producer(buf); e = engine(); cold = []; n = 0
        while not p.paused and n < 400:
            if n % 3 == 0: e.last_greeks += .3
            h = time.perf_counter_ns(); p.send(e, None, started=h); cold.append((time.perf_counter_ns() - h) / 1e6); n += 1
        c = cold[1:p.seq]
        print(f"reader NOT reading (starved or still starting): frames accepted {p.seq}, then stopped with "
              f"'{B.ERROR[B.get(buf, B.FAULT)]}' on send number {n} = {p.seq / 10:.0f} s of steps (SLOTS={B.SLOTS}, most the layout allows "
              f"{min(256, B.HEADER - B.SLOT_MAP)})")
        print(f"  those sends, each to a fresh slot, ms: middle {statistics.median(c):.3f}, 99th {pct(c, .99):.3f}, worst {max(c):.3f}")
        del buf, p
    finally:
        shm.close(); shm.unlink()

def tree(root):
    out = []
    for p in sorted(root.rglob("*")):
        out.append(f"    {p.relative_to(root).as_posix()}" + ("/" if p.is_dir() else f"  {p.stat().st_size} bytes"))
    return out

def race(first_step_s, label, emulate=True, delay=0, load=0, measure=False):
    """The real Link and the real companion. The 'engine' here only calls after_step ten times a second."""
    myroot = HERE / "tmp" / f"root_{label}"; (myroot / "learning").mkdir(parents=True, exist_ok=True)
    for f in ("bench.json", "expiry_switch.json"):          # copies of the live inputs, as the live data folder has them
        shutil.copyfile(ROOT / "data" / "learning" / f, myroot / "learning" / f)
    said = []; cfg = NS(DATA_DIR=str(myroot), PORT=PORT, ROOT=str(ROOT)); e = engine()
    real = B.subprocess.Popen
    def slow(argv, **kw):                                  # the same companion, started `delay` seconds late (stand-in for a busy machine)
        code = (f"import time,sys,runpy; time.sleep({delay}); "
                "runpy.run_module('research.audits.doc210.live_worker', run_name='__main__')")
        return real([argv[0], "-B", "-c", code] + argv[4:], **kw)
    busy = [real([sys.executable, "-c", "while True: pass"], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) for _ in range(load)]
    if delay: B.subprocess.Popen = slow
    try:
        psutil.cpu_percent(None); link = B.Link(cfg, lambda m: said.append((time.monotonic(), m))); t0 = time.monotonic()
    finally:
        B.subprocess.Popen = real
    beat = paused_at = None; seq_at_pause = None; calls_after = 0; M = {}
    try:
        while time.monotonic() - t0 < (45 if load else 150):
            now = time.monotonic() - t0
            if beat is None and B.get(link.buf, B.HEART): beat = now
            if emulate and now >= first_step_s and (not measure or beat is not None):
                if not link.paused:
                    link.after_step(e, True, time.perf_counter())
                    if link.paused: paused_at, seq_at_pause = time.monotonic() - t0, link.seq
                elif beat is not None and calls_after < 30:
                    link.after_step(e, True, time.perf_counter()); calls_after += 1      # the engine does not even call it
            if measure and beat is not None and not link.paused:
                w = psutil.Process(link.proc.pid); c = w.cpu_times(); c = c.user + c.system
                if now >= beat + 4 and "a" not in M: M["a"] = (now, c, link.seq)
                if now >= beat + 16 and "b" not in M: M["b"] = (now, c, link.seq); M["rss"] = w.memory_info().rss
                if "b" not in M: time.sleep(.1); continue
            if beat is not None and (not emulate or link.paused and calls_after >= 30 or now > max(beat + 3, 16)): break
            if link.proc.poll() is not None and beat is None and now > 60: break
            time.sleep(.1 if emulate else .02)
        load = psutil.cpu_percent(None)
        print(f"[{label}] first heartbeat after {beat if beat is None else round(beat, 1)} s | machine {load:.0f} % busy"
              + ("" if not emulate else f" | engine's first step at {first_step_s} s | frames sent {link.seq}, read {B.get(link.buf, B.TAIL)}"))
        if "b" in M:
            (ta, ca, sa), (tb, cb, sb) = M["a"], M["b"]
            print(f"[{label}] companion while tracking, all books flat: {sb - sa} frames in {tb - ta:.1f} s, {(cb - ca) * 1000 / max(1, sb - sa):.2f} ms "
                  f"of processor a frame = {(cb - ca) / (tb - ta) * 100:.1f} % of one processor | memory {M['rss'] / 2**20:.0f} MB")
        if emulate:
            if paused_at is None: print(f"[{label}] comparison still running when I stopped looking (not dropped)")
            else:
                print(f"[{label}] DROPPED at {paused_at:.1f} s: '{said[-1][1] if said else ''}' | frames sent by then {seq_at_pause}")
                print(f"[{label}] after the companion's heartbeat arrived I called after_step {calls_after} more times: paused={link.paused}, "
                      f"frames sent {link.seq} (no retry)")
    finally:
        for b in busy: b.kill()
        t = time.monotonic()
        try: link.close()
        except Exception as exc: print(f"[{label}] close: {type(exc).__name__}: {exc}")
        print(f"[{label}] close took {time.monotonic() - t:.1f} s, companion exit code {link.proc.returncode}")
    print(f"[{label}] left behind under {myroot.name}/shadow24_{PORT}/:"); print("\n".join(tree(myroot / f"shadow24_{PORT}")))

if WHAT in ("all", "cost"): cost()
if WHAT in ("all", "beat"):
    race(0, "beat1", emulate=False)
if WHAT in ("all", "race"):
    race(4.0, "race")
if WHAT == "slow":
    race(4.0, "slow9", delay=9)
if WHAT == "cpu":
    race(0.0, "cpu", measure=True)
if WHAT == "load":
    race(4.0, "load12", load=12)
