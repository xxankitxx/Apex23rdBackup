"""What the worker's imports load and start. Same environment overrides as live_worker.serve(). Private data dir."""
import os, sys, time, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent
for k in list(os.environ):
    if k.startswith("APEX_") and k != "APEX_PORT":
        del os.environ[k]
priv = HERE / "doc210" / "probe"
os.environ.update(APEX_DATA=str(priv), APEX_RESEARCH=str(priv / "research"), APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_LAUNCH_MODE="live",
                  OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
sys.path.insert(0, r"D:\ApexOptions"); os.chdir(r"D:\ApexOptions")
import psutil
p = psutil.Process()
c0, w0 = time.process_time(), time.perf_counter()
from research.audits.doc210 import live_bridge
from apex import config
c1 = time.process_time()
from research.audits.doc210.display import render
from research.audits.doc210.live_session import Comparison
c2, w2 = time.process_time(), time.perf_counter()
mods = sorted(m for m in sys.modules if m.startswith("apex"))
print("import cpu_s: config %.2f, rest %.2f, total %.2f; wall %.2f" % (c1 - c0, c2 - c1, c2 - c0, w2 - w0))
print("apex modules:", len(mods))
print("notable:", [m for m in mods if any(s in m for s in ("feed", "gateway", "audio", "voice", "learning", "nightly", "register", "breeze", "preview", "forecast_lab", "host_perf", "ledger", "daystate"))])
print("third-party:", [m for m in ("sklearn", "pandas", "scipy", "pygame", "winsound", "breeze_connect", "socketio", "fastapi", "uvicorn", "torch", "numba", "joblib", "requests") if m in sys.modules])
print("python threads:", [(t.name, t.daemon) for t in threading.enumerate()])
print("os threads:", p.num_threads(), "rss_mb: %.1f" % (p.memory_info().rss / 2**20))
print("priority:", p.nice())
