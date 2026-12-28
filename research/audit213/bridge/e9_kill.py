"""Audit 213 / bridge. Kill the (fake) engine hard and watch what is left: worker processes, the mapping, the report.
The fake engine is e1_init.py in "kill" mode (creates the real Link + real worker, then sleeps). Only my own
processes are killed, by pid. usage: python e9_kill.py global|venv"""
import json, os, subprocess, sys, time
from multiprocessing import shared_memory
from pathlib import Path
import psutil
HERE = Path(__file__).resolve().parent
which = sys.argv[1]
exe = {"global": sys.executable if "venv" not in sys.executable.lower() else sys._base_executable,
       "venv": "D:/ApexOptions/.venv/Scripts/python.exe"}[which]
tag = "k_" + which
p = subprocess.Popen([exe, "-B", str(HERE / "e1_init.py"), tag, "kill"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
line = ""
t0 = time.monotonic()
for line in p.stdout:
    if line.startswith("WAITING-TO-BE-KILLED") or line.startswith("FIRST") or line.startswith("python"):
        print("  fake engine:", line.strip()[:200], flush=True)
    if line.startswith("WAITING-TO-BE-KILLED"):
        break
parts = line.split()
engine_pid, name, workers = int(parts[1]), parts[2], [int(x) for x in parts[3:]]
launcher_tree = [psutil.Process(p.pid)] + psutil.Process(p.pid).children(recursive=True)
print(f"  Popen pid {p.pid} ({which}); real engine pid {engine_pid}; worker tree {workers}; mapping {name}", flush=True)
print("  tree under the Popen handle:", [(q.pid, q.name()) for q in launcher_tree], flush=True)
k = time.monotonic()
p.terminate()                                   # what run_apex.stop_children does to a child it gives up on
print(f"  terminate() sent to pid {p.pid}", flush=True)
gone_engine = gone_workers = freed = None
while time.monotonic() - k < 40:
    if gone_engine is None and not psutil.pid_exists(engine_pid):
        gone_engine = time.monotonic() - k
    alive = [w for w in workers if psutil.pid_exists(w) and psutil.Process(w).name().lower().startswith("python")]
    if gone_workers is None and not alive:
        gone_workers = time.monotonic() - k
    if freed is None:
        try:
            m = shared_memory.SharedMemory(name=name, create=False, track=False); m.close()
        except FileNotFoundError:
            freed = time.monotonic() - k
    if gone_engine is not None and gone_workers is not None and freed is not None:
        break
    time.sleep(0.05)
print(f"RESULT {which}: real engine process gone after {gone_engine} s; worker python gone after {gone_workers} s; mapping freed after {freed} s (None = still there at 40 s)", flush=True)
for pid in [engine_pid] + workers:
    if psutil.pid_exists(pid):
        try:
            q = psutil.Process(pid)
            if q.name().lower().startswith("python"):
                print("  LEFT BEHIND, killing my own process", pid, q.cmdline()[:5]); q.kill()
        except psutil.Error:
            pass
root = HERE / "run" / ("data_" + tag) / "shadow24_9487"
cur = root / "current.txt"
if cur.exists():
    rep = root / cur.read_text("ascii") / "comparison.json"
    r = json.loads(rep.read_bytes())
    print("  report left on disk: status", r.get("status"), "| issues", r.get("issues"))
