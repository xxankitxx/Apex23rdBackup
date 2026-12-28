"""Do threads / child processes started from the +2 thread inherit its level or the process class? And the helpers' cost."""
import ctypes, json, os, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
k = ctypes.WinDLL("kernel32"); k.GetCurrentThread.restype = k.GetCurrentProcess.restype = ctypes.c_void_p
lvl = lambda: k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
NAMES = {0x20: "NORMAL", 0x40: "IDLE", 0x80: "HIGH", 0x4000: "BELOW_NORMAL", 0x8000: "ABOVE_NORMAL"}
cls = lambda: NAMES.get(k.GetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess())))
if len(sys.argv) > 1:
    print(json.dumps([cls(), lvl()])); sys.exit(0)
c0 = time.process_time(); w0 = time.perf_counter()
from apex.host_perf import ensure_live_priority, live_dispatch
log = []
ensure_live_priority("apex.engine_main", log.append)
print("ensure_live_priority (with imports): cpu %.1f ms, wall %.1f ms (wall-clock, machine busy)" % ((time.process_time() - c0) * 1e3, (time.perf_counter() - w0) * 1e3))
out = {}
with live_dispatch("engine", log.append):
    out["engine thread"] = lvl()
    t = threading.Thread(target=lambda: out.__setitem__("thread started from the +2 thread", lvl())); t.start(); t.join()
    r = subprocess.run([sys.executable, "-B", __file__, "child"], capture_output=True, text=True, env=os.environ)
    out["child process started from the +2 thread [class, level]"] = json.loads(r.stdout)
    r = subprocess.run([sys.executable, "-B", __file__, "child"], capture_output=True, text=True, env=os.environ,
                       creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
    out["child with the worker's BELOW_NORMAL flag [class, level]"] = json.loads(r.stdout)
out["engine thread after"] = lvl()
for kk, v in out.items(): print(f"{kk}: {v}")
n = 2000; c0 = time.process_time(); w0 = time.perf_counter()
for _ in range(n):
    with live_dispatch("engine", lambda m: None): pass
print("live_dispatch enter+exit: cpu %.1f us each, wall %.1f us each (n=%d; process_time is coarse, 15.6 ms ticks)" % ((time.process_time() - c0) / n * 1e6, (time.perf_counter() - w0) / n * 1e6, n))
print("own class:", cls(), "| log:", log)
