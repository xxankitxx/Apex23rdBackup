"""Which spellings of APEX_THREAD_BOOST switch the thread boost off? Child started like the engine (ABOVE_NORMAL, live)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CHILD = ("import ctypes,sys;from apex.host_perf import live_dispatch;k=ctypes.WinDLL('kernel32');"
         "k.GetCurrentThread.restype=ctypes.c_void_p;log=[]\n"
         "with live_dispatch('engine',log.append): print(k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread())),log)")
for word in ("0", "off", "false", "no", "OFF", " 0", "00", "1"):
    env = dict(os.environ, APEX_LAUNCH_MODE="live", APEX_THREAD_BOOST=word, PYTHONPATH=ROOT, APEX_PORT="9489",
               APEX_DATA=os.path.join(HERE, "data_9489"))
    r = subprocess.run([sys.executable, "-B", "-c", CHILD], cwd=HERE, env=env, capture_output=True, text=True,
                       creationflags=subprocess.ABOVE_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW, timeout=60)
    print(f"APEX_THREAD_BOOST={word!r:8} -> thread level inside, log: {r.stdout.strip() or r.stderr.strip()[-200:]}")
