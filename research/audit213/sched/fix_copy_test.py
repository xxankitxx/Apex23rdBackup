"""Try the two proposed replacements on a COPY of apex/host_perf.py (host_perf_fix_copy.py in this folder)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CHILD = r'''
import ctypes, json, os, sys
if sys.argv[1] == "no_psutil": sys.modules["psutil"] = None
import host_perf_fix_copy as hp
k = ctypes.WinDLL("kernel32"); k.GetCurrentThread.restype = k.GetCurrentProcess.restype = ctypes.c_void_p
N = {0x20: "NORMAL", 0x40: "IDLE", 0x80: "HIGH", 0x4000: "BELOW_NORMAL", 0x8000: "ABOVE_NORMAL"}
cls = lambda: N.get(k.GetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess())))
lvl = lambda: k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
log = []; a = cls(); hp.ensure_live_priority("apex.engine_main", log.append); b = cls()
with hp.live_dispatch("engine", log.append): inside = lvl()
print(json.dumps([a, b, inside, lvl(), log]))
'''
F = {"ABOVE": subprocess.ABOVE_NORMAL_PRIORITY_CLASS, "NORMAL": 0, "HIGH": subprocess.HIGH_PRIORITY_CLASS, "BELOW": subprocess.BELOW_NORMAL_PRIORITY_CLASS}
print("python:", sys.executable)
for case, flag, boost in (("plain", "ABOVE", None), ("plain", "NORMAL", None), ("plain", "HIGH", None), ("plain", "BELOW", None),
                          ("no_psutil", "ABOVE", None), ("plain", "ABOVE", "0"), ("plain", "ABOVE", "0 "), ("plain", "ABOVE", "1")):
    env = dict(os.environ, APEX_LAUNCH_MODE="live", PYTHONPATH=HERE); env.pop("APEX_THREAD_BOOST", None)
    if boost is not None: env["APEX_THREAD_BOOST"] = boost
    r = subprocess.run([sys.executable, "-B", "-c", CHILD, case], cwd=HERE, env=env, capture_output=True, text=True, timeout=60,
                       creationflags=F[flag] | subprocess.CREATE_NO_WINDOW)
    print(f"{case:10s} flag={flag:6s} boost={boost!r:5} -> {r.stdout.strip() or r.stderr.strip()[-300:]}")
