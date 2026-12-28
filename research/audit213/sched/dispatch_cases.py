"""Audit 213 "sched", question 3: ensure_live_priority and live_dispatch under every start condition.

Each case is a throw-away child started with the interpreter that runs this file (so: once with py -3.13, once with
.venv/Scripts/python.exe), with a chosen Windows creation flag, APEX_LAUNCH_MODE=live, private APEX_DATA / APEX_PORT.
The child only calls the two helpers in apex/host_perf.py and reads its own class and thread level through kernel32.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

CHILD = r'''
import ctypes, json, os, sys
case = sys.argv[1]
k = ctypes.WinDLL("kernel32")
k.GetCurrentThread.restype = k.GetCurrentProcess.restype = ctypes.c_void_p
NAMES = {0x20: "NORMAL", 0x40: "IDLE", 0x80: "HIGH", 0x100: "REALTIME", 0x4000: "BELOW_NORMAL", 0x8000: "ABOVE_NORMAL"}
cls = lambda: NAMES.get(k.GetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess())), "?")
lvl = lambda: k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
out = dict(case=case, cls_start=cls())
if case == "no_psutil":
    sys.modules["psutil"] = None
if case == "two_cpus":
    import psutil
    psutil.Process().cpu_affinity([0, 1])
if case == "three_cpus":
    import psutil
    psutil.Process().cpu_affinity([0, 1, 2])
if case == "four_cpus":
    import psutil
    psutil.Process().cpu_affinity([0, 1, 2, 3])
from apex.host_perf import ensure_live_priority, live_dispatch
log = []
module = "apex.gateway" if case == "gateway" else "apex.engine_main"
role = {"websocket_role": "websocket", "gateway": "gateway"}.get(case, "engine")
ensure_live_priority(module, log.append)
out["cls_after_ensure"] = cls()
if case == "level_plus1":
    k.SetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()), 1)
if case == "log_raises":
    def bad(msg):
        raise RuntimeError("log broke")
    logf = bad
else:
    logf = log.append
out["level_before"] = lvl()
raised = None
class Boom(Exception): pass
exc = {"raise_Boom": Boom("x"), "raise_SystemExit": SystemExit(3), "raise_KeyboardInterrupt": KeyboardInterrupt(),
       "raise_StopIteration": StopIteration("s"), "raise_GeneratorExit": GeneratorExit()}.get(case)
try:
    with live_dispatch(role, logf):
        out["level_inside"] = lvl()
        if exc is not None:
            raise exc
except BaseException as e:
    raised = type(e).__name__ + (" same object" if e is exc else " DIFFERENT OBJECT")
out["raised"] = raised
out["level_after"] = lvl()
out["log"] = log
print(json.dumps(out))
'''

FLAGS = {"ABOVE": subprocess.ABOVE_NORMAL_PRIORITY_CLASS, "NORMAL": 0, "HIGH": subprocess.HIGH_PRIORITY_CLASS,
         "BELOW": subprocess.BELOW_NORMAL_PRIORITY_CLASS, "IDLE": subprocess.IDLE_PRIORITY_CLASS}
CASES = [("plain", "ABOVE", {}), ("websocket_role", "ABOVE", {}), ("plain", "NORMAL", {}), ("plain", "HIGH", {}),
         ("plain", "BELOW", {}), ("plain", "IDLE", {}), ("no_psutil", "ABOVE", {}), ("no_psutil", "NORMAL", {}),
         ("two_cpus", "ABOVE", {}), ("three_cpus", "ABOVE", {}), ("four_cpus", "ABOVE", {}),
         ("level_plus1", "ABOVE", {}), ("log_raises", "ABOVE", {}),
         ("plain", "ABOVE", {"APEX_THREAD_BOOST": "0"}), ("plain", "ABOVE", {"APEX_THREAD_BOOST": "1"}),
         ("plain", "ABOVE", {"APEX_THREAD_BOOST": ""}), ("plain", "ABOVE", {"APEX_LAUNCH_MODE": "replay"}),
         ("gateway", "ABOVE", {}),
         ("raise_Boom", "ABOVE", {}), ("raise_SystemExit", "ABOVE", {}), ("raise_KeyboardInterrupt", "ABOVE", {}),
         ("raise_StopIteration", "ABOVE", {}), ("raise_GeneratorExit", "ABOVE", {})]

print("python:", sys.executable)
for case, flag, extra in CASES:
    env = dict(os.environ, APEX_LAUNCH_MODE="live", APEX_PORT="9489", APEX_DATA=os.path.join(HERE, "data_9489"),
               PYTHONPATH=ROOT, PYTHONUNBUFFERED="1")
    env.pop("APEX_THREAD_BOOST", None)
    env.update(extra)
    r = subprocess.run([sys.executable, "-B", "-c", CHILD, case], cwd=HERE, env=env, capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, timeout=60, creationflags=FLAGS[flag] | subprocess.CREATE_NO_WINDOW)
    if r.returncode != 0 or not r.stdout.strip():
        print(f"{case:24s} flag={flag:6s} {extra} CHILD FAILED rc={r.returncode}: {r.stderr.strip()[-300:]}")
        continue
    o = json.loads(r.stdout.strip().splitlines()[-1])
    print(f"{case:24s} flag={flag:6s} {json.dumps(extra) if extra else '':32s} class {o['cls_start']}->{o['cls_after_ensure']:12s} "
          f"level {o['level_before']}/{o.get('level_inside')}/{o['level_after']} raised={o['raised']} log={o['log']}")
