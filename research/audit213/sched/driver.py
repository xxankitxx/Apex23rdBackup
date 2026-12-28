"""Start a probe file the way run_apex.spawn starts the live feed or engine (flags, env), on a private port and data
folder. Usage: <python> driver.py <probe.py> [live|check] [args...]. Offline; never touches the live data or port."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
probe, mode, rest = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "live"), sys.argv[3:]
env = dict(os.environ)
env["PYTHONPATH"] = ROOT
env.update(APEX_PORT="9489", APEX_DATA=os.path.join(HERE, "data_9489"), APEX_LAUNCH_MODE=mode,
           PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
flags = subprocess.ABOVE_NORMAL_PRIORITY_CLASS if mode == "live" else 0       # run_apex.spawn_flags for the feed / engine
p = subprocess.run([sys.executable, "-B", os.path.join(HERE, probe)] + rest, cwd=HERE, env=env, creationflags=flags,
                   timeout=200, stdin=subprocess.DEVNULL)
sys.exit(p.returncode)
