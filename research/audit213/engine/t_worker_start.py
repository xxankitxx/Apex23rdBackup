"""How long does the SHADOW 24 worker need from its start to its first heartbeat?
The engine switches the comparison off for the whole day if that is more than 12 s (live_bridge.py line 330).
Spawned exactly as Link.__init__ does, but with a data folder inside research/audit213/engine and port 9481."""
import os, sys, time, subprocess
from pathlib import Path
from multiprocessing import shared_memory
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
os.environ["APEX_PORT"] = "9481"
from research.audits.doc210 import live_bridge as ring

data = Path(ROOT, "research/audit213/engine/wdata").resolve()
data.mkdir(exist_ok=True)
shm = shared_memory.SharedMemory(create=True, size=ring.SIZE)
buf = shm.buf
ring.initialize(buf)
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
flags = subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW
t0 = time.monotonic()
proc = subprocess.Popen([sys.executable, "-B", "-m", "research.audits.doc210.live_worker",
                         shm.name, str(os.getpid()), str(data), "9481"],
                        env=env, cwd=ROOT, creationflags=flags, stdin=subprocess.DEVNULL)
first = None
while time.monotonic() - t0 < 120:
    if ring.get(buf, ring.HEART):
        first = time.monotonic() - t0
        break
    if proc.poll() is not None:
        break
    time.sleep(0.02)
print("seconds to first heartbeat:", None if first is None else round(first, 2), "| worker exit so far:", proc.poll())
ring.put(buf, ring.STOP, 1)
try:
    proc.wait(timeout=20)
except subprocess.TimeoutExpired:
    proc.terminate(); proc.wait(5)
print("worker exit code:", proc.returncode)
del buf
shm.close(); shm.unlink()
