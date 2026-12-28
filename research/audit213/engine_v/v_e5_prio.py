"""E5: live_dispatch in a throw-away interpreter. Only this process's own priority is touched."""
import ctypes
import os

import _env

_env.private("prio")
import psutil  # noqa: E402
from apex import host_perf  # noqa: E402

k = ctypes.WinDLL("kernel32")
k.GetCurrentThread.restype = ctypes.c_void_p
level = lambda: k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))
said = []


def go(label, role="engine"):
    said.clear()
    before = level()
    with host_perf.live_dispatch(role, said.append):
        inside = level()
    print(f"{label}: level before {before}, inside {inside}, after {level()} | said {said}")


print("process class at start:", psutil.Process().nice())
go("1 no launch mode set (a test, a replay)")
os.environ["APEX_LAUNCH_MODE"] = "live"
go("2 live, process class NORMAL")
host_perf.ensure_live_priority("apex.engine_main", said.append)
print("   ensure_live_priority ->", psutil.Process().nice(), said)
os.environ.pop("APEX_THREAD_BOOST", None)
go("3 live, ABOVE_NORMAL, switch unset (the normal launch)")
go("4 same, role websocket", "websocket")
os.environ["APEX_THREAD_BOOST"] = "0"
go("5 live, APEX_THREAD_BOOST=0")
os.environ["APEX_THREAD_BOOST"] = "1"
go("6 live, APEX_THREAD_BOOST=1")
print("logical CPUs allowed:", len(psutil.Process().cpu_affinity()))
