"""Audit 213 / books: repeat of worker_start.py without added load, plus the plain import time of the companion's
modules at normal priority, plus the processor load at each run."""
import os, subprocess, sys, time
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import psutil
import importlib.util
spec = importlib.util.spec_from_file_location("ws", os.path.join(HERE, "worker_start.py"))
src = open(os.path.join(HERE, "worker_start.py"), encoding="utf-8").read().split("print(\"logical processors:\"")[0]
ns = {"__name__": "ws", "__file__": os.path.join(HERE, "worker_start.py")}; exec(compile(src, "worker_start.py", "exec"), ns)
env = {k: v for k, v in os.environ.items() if not k.startswith("APEX_")}
env.update(APEX_DATA=os.path.join(HERE, "tmp", "doc210", "imp"), APEX_RESEARCH=os.path.join(HERE, "tmp", "doc210", "imp", "research"), APEX_PORT="9482", APEX_FAST="1")
for i in range(3):
    psutil.cpu_percent(None); t = time.monotonic()
    subprocess.run([sys.executable, "-B", "-c", "from research.audits.doc210.live_session import Comparison"], cwd=ROOT, env=env, check=True)
    imp = time.monotonic() - t; load1 = psutil.cpu_percent(None)
    took, ok = ns["once"](0); load2 = psutil.cpu_percent(None)
    print(f"run {i + 1}: plain import of the companion's modules at normal priority {imp:4.1f} s (machine {load1:.0f} % busy) | "
          f"real companion, below-normal priority, first heartbeat after {took:4.1f} s (machine {load2:.0f} % busy)" + ("" if ok else " never came"))
