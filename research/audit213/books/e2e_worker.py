"""Audit 213 / books: where does the real "Shadow 24" companion process write?
Starts the REAL worker (research.audits.doc210.live_worker) exactly as the engine does, but on a private buffer, with
this script as its "engine", the data root set to this audit folder and port 9482. Feeds it 60 frames from ChatGPT's
own fake engine (170 real paper books), then asks it to stop. Before and after, every file under D:/ApexOptions/data
(paper, learning, logs, conductor, shadow24*, top level) is listed with size and time. No feed, engine loop or tape."""
import os, subprocess, sys, time, json
from multiprocessing import shared_memory
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__)); priv = os.path.join(HERE, "tmp", "doc210", "e2e")
MYROOT = os.path.join(HERE, "tmp", "e2e_root")
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_DATA=priv, APEX_RESEARCH=os.path.join(priv, "research"), APEX_PORT="9482", APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, ROOT)
from research.audits.doc210.test_live_session import observation
from research.audits.doc210 import live_bridge as B

def listing():
    out = {}
    for sub in ("", "paper", "learning", "logs", "conductor", "research"):
        d = os.path.join(ROOT, "data", sub)
        if os.path.isdir(d):
            for n in os.listdir(d):
                p = os.path.join(d, n)
                try: s = os.stat(p); out[p] = (s.st_size, s.st_mtime_ns)
                except OSError: pass
    for d, _, fs in os.walk(ROOT):                      # stray files in the project's top folder
        for n in fs:
            p = os.path.join(d, n); s = os.stat(p); out[p] = (s.st_size, s.st_mtime_ns)
        break
    for n in os.listdir(os.path.join(ROOT, "data")):
        if n.startswith("shadow24"):
            for d, _, fs in os.walk(os.path.join(ROOT, "data", n)):
                for f in fs:
                    p = os.path.join(d, f); s = os.stat(p); out[p] = (s.st_size, s.st_mtime_ns)
    return out

before = listing(); os.makedirs(MYROOT, exist_ok=True)
e = observation(); shm = shared_memory.SharedMemory(create=True, size=B.SIZE); child = None
try:
    buf = shm.buf; B.initialize(buf); w = B.Producer(buf)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    child = subprocess.Popen([sys.executable, "-B", "-m", "research.audits.doc210.live_worker", shm.name, str(os.getpid()),
                              MYROOT, "9482"], env=env, cwd=ROOT, creationflags=flags, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    t_end = time.monotonic() + 60
    while not B.get(buf, B.HEART):
        if child.poll() is not None or time.monotonic() > t_end: raise SystemExit("worker did not start: " + (child.stdout.read() or ""))
        time.sleep(.05)
    t0 = e.now_s; base = e._shadow24_time
    for i in range(60):
        e.now_s = e.ctx["now_s"] = t0 + i * .1; e._shadow24_time = base + i * 100_000_000
        e._shadow24_quote_time = e._shadow24_time + 123456
        if i % 3 == 0: e.last_greeks += .3
        w.send(e)
        if w.paused: raise SystemExit("sender stopped: " + B.ERROR[B.get(buf, B.FAULT)] + " " + w.detail)
        time.sleep(.02)
    t_end = time.monotonic() + 60
    while B.get(buf, B.TAIL) < w.seq and child.poll() is None and time.monotonic() < t_end: time.sleep(.05)
    B.put(buf, B.STOP, 1); rc = child.wait(timeout=30); out = child.stdout.read()
    print("worker exit code:", rc, "| frames sent", w.seq, "| frames read", B.get(buf, B.TAIL), "| worker said:", out.strip()[:300])
finally:
    if child is not None and child.poll() is None:
        child.terminate(); child.wait(timeout=10)
    del buf
    try: shm.close()
    finally: shm.unlink()
after = listing()
new = sorted(p for p in after if p not in before); chg = sorted(p for p in after if p in before and after[p] != before[p]); gone = sorted(p for p in before if p not in after)
print("under D:/ApexOptions/data and the project's top folder during the run: new", new, "| changed", chg, "| gone", gone)
made = []
for d, _, fs in os.walk(MYROOT):
    for f in fs: made.append(os.path.relpath(os.path.join(d, f), MYROOT).replace("\\", "/"))
import re
print("files the worker made under the root it was given:", len(made)); kinds = {}
for m in made: kinds[re.sub(r"[0-9a-f]{32}", "<session>", m)] = kinds.get(re.sub(r"[0-9a-f]{32}", "<session>", m), 0) + 1
for k in sorted(kinds): print("   ", k)
cur = open(os.path.join(MYROOT, "shadow24_9482", "current.txt")).read(); rep = json.load(open(os.path.join(MYROOT, "shadow24_9482", cur, "comparison.json")))
print("its report:", {k: rep.get(k) for k in ("day", "status", "steps", "comparable", "issues", "coverage")}, "| pairs", len(rep.get("books", {})))
