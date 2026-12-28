"""Audit 213 / bridge. CPU and wall time of each thing live_worker does BEFORE its first heartbeat.
Same order as research/audits/doc210/live_worker.py main() + serve(). Private data folder, port 9487."""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
private = HERE / "run" / "stages" / "state" / "x"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
sys.path.insert(0, "D:/ApexOptions")
os.chdir("D:/ApexOptions")
marks = [("interpreter up", time.process_time(), time.perf_counter())]


def mark(label):
    marks.append((label, time.process_time(), time.perf_counter()))


from research.audits.doc210 import live_bridge as ring          # module import of live_worker
mark("import live_bridge (orjson, rules)")
os.environ.update(APEX_DATA=str(private), APEX_RESEARCH=str(private / "research"), APEX_FAST="1", APEX_PORT="9487")
from apex import config
mark("from apex import config")
from research.audits.doc210.display import render               # first save("Waiting ...")
mark("import display (first report)")
from research.audits.doc210.live_session import Comparison      # the engine library
mark("import live_session (apex engine library)")
prev = marks[0]
for label, cpu, wall in marks[1:]:
    print(f"{label:45s} CPU {cpu - prev[1]:6.2f} s   wall {wall - prev[2]:6.2f} s")
    prev = (label, cpu, wall)
print(f"{'TOTAL before the first heartbeat':45s} CPU {marks[-1][1] - marks[0][1]:6.2f} s   wall {marks[-1][2] - marks[0][2]:6.2f} s"
      f"   (+ interpreter start {marks[0][1]:.2f} s CPU)")
print("modules loaded:", len(sys.modules))
