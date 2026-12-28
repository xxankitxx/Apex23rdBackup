"""launcher_v: stand-in for the live engine's start, up to the point where it starts the Shadow 24 worker.
Does the engine's real imports (apex.engine_main, host_perf + psutil, research.audits.doc210.live_bridge), then starts
the STAND-IN worker (rig/, it only sleeps) with the same Popen shape as live_bridge.py:306-309.
It builds NO Engine, NO Table, NO Link: so it reaches the worker start EARLIER than the real engine would."""
import json, os, subprocess, sys, time
t0 = time.time()
sys.path.insert(0, os.getcwd())                             # started by path: the project root is the cwd
stamp, rig = sys.argv[1], sys.argv[2]
import apex.engine_main                                    # noqa: the real import cost
t1 = time.time()
from apex import host_perf                                 # noqa
import psutil                                              # noqa: ensure_live_priority imports it
from research.audits.doc210.live_bridge import Link        # noqa: the real import cost
t2 = time.time()
flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
p = subprocess.Popen([sys.executable, "-B", "-m", "research.audits.doc210.live_worker",
                      "wnsm_verifier", str(os.getpid()), r"D:\ApexOptions\data", "8780"],
                     env=env, cwd=rig, creationflags=flags, stdin=subprocess.DEVNULL)
t3 = time.time()
with open(stamp, "w") as f:
    json.dump({"start": t0, "imported": t1, "bridge": t2, "worker": t3, "worker_pid": p.pid, "pid": os.getpid()}, f)
p.wait()
