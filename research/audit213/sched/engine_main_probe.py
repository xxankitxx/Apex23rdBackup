"""Run the REAL apex.engine_main.main() lines 4371-4405 with the heavy objects replaced by stubs (no Table, no shared
memory, no Engine, Shadow 24 off). Shows: the boost is on the thread that runs eng.run(), what is logged, that an
exception out of run() leaves main() unchanged and that the thread level is restored. Started by driver.py."""
import ctypes, os, sys
assert os.environ["APEX_PORT"] == "9489" and "audit213" in os.environ["APEX_DATA"]
os.environ["APEX_SHADOW24"] = "0"
from apex import engine_main as em
k = ctypes.WinDLL("kernel32"); k.GetCurrentThread.restype = ctypes.c_void_p
lvl = lambda: k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
seen = {}
class Boom(Exception): pass
class StubEngine:
    def __init__(self, t, blob, mode): seen["mode"] = mode
    def run(self):
        seen["level in run()"] = lvl()
        if os.environ.get("PROBE_RAISE"): raise Boom("from eng.run()")
em.Table = lambda: object(); em.StateBlob = lambda: object(); em.Engine = StubEngine
lines = []
real_log = em.log
em.log = lambda m: lines.append(m)
sys.argv = ["apex.engine_main", "live"]
for raise_it in ("", "1"):
    os.environ["PROBE_RAISE"] = raise_it; lines.clear(); seen.clear(); out = None
    before = lvl()
    try:
        em.main()
    except BaseException as e:
        out = type(e).__name__
    print(f"raise={bool(raise_it)} level before {before}, in run() {seen.get('level in run()')}, after {lvl()} | main() raised {out} | log {lines}")
print("FEED_SYNC_DISPATCH", em.config.FEED_SYNC_DISPATCH, "| PAPER_ONLY", em.config.PAPER_ONLY, "| engine.log opened in", os.path.dirname(em.LOG.name))
os._exit(0)
