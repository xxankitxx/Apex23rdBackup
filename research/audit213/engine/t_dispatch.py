"""host_perf.ensure_live_priority and live_dispatch in a throw-away interpreter of my own (no other process touched)."""
import ctypes, os, sys
sys.path.insert(0, "D:/ApexOptions")
os.environ["APEX_PORT"] = "9481"
from apex.host_perf import ensure_live_priority, live_dispatch
k = ctypes.WinDLL("kernel32"); k.GetCurrentThread.restype = ctypes.c_void_p
level = lambda: k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
said = []
print("A not a live launch:", end=" ")
with live_dispatch("engine", said.append): print("level inside", level(), "| said", said)
os.environ["APEX_LAUNCH_MODE"] = "live"
print("B live, process class still NORMAL:", end=" ")
with live_dispatch("engine", said.append): print("level inside", level(), "| said", said[-1:])
ensure_live_priority("apex.engine_main", said.append); print("C", said[-1])
with live_dispatch("engine", said.append): print("D level inside", level(), "| said", said[-1])
print("E level after", level())
try:
    with live_dispatch("websocket", said.append):
        raise RuntimeError("socket dropped")
except RuntimeError as e:
    print("F body error passes through:", e, "| level after", level())
def bad_log(msg): raise OSError("log file locked")
with live_dispatch("engine", bad_log): print("G log that raises: level inside", level())
print("H level after", level())
os.environ["APEX_THREAD_BOOST"] = "0"
with live_dispatch("engine", said.append): print("I switched off: level inside", level(), "| said", said[-1])
