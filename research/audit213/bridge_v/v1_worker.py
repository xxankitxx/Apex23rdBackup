"""Verifier. Real worker, private folder, port 9497. args: case tag [copy]
start13: hold the worker (suspend) for 13 s at launch; natural: no interference; stall: hold 14 s once tracking;
slow: make the reader slower than 10 a second by duty-cycling suspend; hang: suspended worker then close()"""
import json, os, sys, time
from pathlib import Path
case, tag = sys.argv[1:3]
HERE = Path(__file__).resolve().parent
root = str(HERE/"copy") if "copy" in sys.argv else None
data = HERE/"run"/"doc210"/tag
for n in list(os.environ):
    if n.startswith("APEX_"): del os.environ[n]
os.environ.update(APEX_PORT="9497", APEX_DATA=str(data), APEX_RESEARCH=str(data/"research"), APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import psutil
from datetime import datetime
from apex import config
if root:   # only the bridge package comes from the copy
    import research.audits as ra
    ra.__path__ = [root + "/research/audits"]; os.environ["PYTHONPATH"] = "D:/ApexOptions"
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
print("bridge file", B.__file__, "python", sys.executable, flush=True)
now = config.now_ist(); e = observation(now.timestamp()); e.day = now.date().isoformat()
snap = e.ctx["entry_snap"]
def stamp():
    t = config.now_ist().timestamp()
    e.now_s = e.ctx["now_s"] = t
    e.now_dt = e.ctx["now_dt"] = datetime.fromtimestamp(t, config.IST)
    e._shadow24_time = int(t*1e9); e._shadow24_quote_time = e._shadow24_time+123456
    snap["recv_ns"] = e._shadow24_time-123456789; snap["ltt"] = t-.25
if "trades" in sys.argv:
    bk = json.loads(Path("data/paper/2026-12-22.json").read_bytes()); bk = bk.get("books", bk)
    c = B.Capture(); c.encode(e)
    for name, b, _ in c.tracked: b.trades.extend((bk.get(name) or {}).get("trades") or [])
born = time.monotonic()
if root:
    config.ROOT = root     # the child starts in the copy
link = B.Link(config, lambda m: print(f"  LOG {time.monotonic()-born:6.1f}s {m}", flush=True))
host = psutil.Process(link.proc.pid)
def fam():
    try: return [host]+host.children(recursive=True)
    except psutil.Error: return []
held = []
def hold():
    global held; held = fam()[::-1]
    for p in held: p.suspend()
def free():
    global held
    for p in held:
        try: p.resume()
        except psutil.Error: pass
    held = []
kin = {}
beat = track = None; lim = 60; t_hold = None; done = False; logged = 0
if case == "start13": hold(); t_hold = born
try:
    while time.monotonic()-born < (150 if case in("stall","slow","hang") else lim):
        t0 = time.perf_counter(); age = time.monotonic()-born
        for p in fam(): kin[p.pid] = p
        if case == "start13" and held and age > 13: free(); print(f"  worker released at {age:.1f}s", flush=True)
        if age > 1.: stamp(); link.after_step(e, True, t0)
        hb, tail = B.get(link.buf, B.HEART), B.get(link.buf, B.TAIL)
        if beat is None and hb: beat = age; print(f"  first beat {age:.1f}s", flush=True)
        if track is None and tail >= 5 and link.seq-tail < 3: track = age; print(f"  tracking, caught up {age:.1f}s sent {link.seq}", flush=True)
        if track and case == "stall" and not done:
            if not held and t_hold is None: hold(); t_hold = age; print(f"  held at {age:.1f}s", flush=True)
            elif held and age-t_hold > 14: free(); done = True; lim = age+10; print(f"  released {age:.1f}s", flush=True)
        if track and case == "slow":   # worker allowed 20 % of the time
            if held and time.monotonic()-t_hold > .8: free(); t_hold = time.monotonic()
            elif not held and time.monotonic()-(t_hold or 0) > .2: hold(); t_hold = time.monotonic()
        if track and case == "hang": hold(); break
        if case == "stall" and done and age > lim: break
        if case in ("natural","start13") and track and age > track+10: break
        if link.paused and case != "stall": 
            free(); time.sleep(4); break
        time.sleep(max(.1-(time.perf_counter()-t0), .005))
    print(f"RESULT {case}: sent {link.seq} read {B.get(link.buf,B.TAIL)} paused {link.paused} fault {B.ERROR.get(B.get(link.buf,B.FAULT))} beat {beat} tracking {track}", flush=True)
finally:
    w = time.perf_counter(); err = None
    if case != "hang": free()
    try: link.close()
    except Exception as x: err = f"{type(x).__name__}: {str(x)[:90]}"
    print(f"close {time.perf_counter()-w:.2f}s err {err} code {link.proc.returncode}", flush=True)
    time.sleep(1.5)
    live = [p for p in kin.values() if p.is_running()]
    print("survivors", live, flush=True)
    for p in live: p.kill()
    for f in data.rglob("comparison.json"):
        r = json.loads(f.read_bytes()); print("report", r["status"], "steps", r["steps"], "sent", r["sent"], "issues", r["issues"], "books with an issue", sum(bool(x["issue"]) for b in r["books"].values() for x in (b["native"], b["variant"])), flush=True)
