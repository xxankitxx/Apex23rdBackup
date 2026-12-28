"""Audit 213 / books: the engine drops the comparison for the day if the companion has not sent its first heartbeat
12 s after it was started (live_bridge.py:330). How long does the real companion take to its first heartbeat here,
quiet and with busy processors? Private buffer, data root in this audit folder, port 9482. No feed, engine or tape."""
import os, subprocess, sys, time
from multiprocessing import shared_memory
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__)); MYROOT = os.path.join(HERE, "tmp", "start_root")
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_PORT="9482", APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, ROOT); os.makedirs(MYROOT, exist_ok=True)
from research.audits.doc210 import live_bridge as B
def once(load):
    busy = [subprocess.Popen([sys.executable, "-c", "while True: pass"], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) for _ in range(load)]
    shm = shared_memory.SharedMemory(create=True, size=B.SIZE); child = None
    try:
        buf = shm.buf; B.initialize(buf)
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        t = time.monotonic()
        child = subprocess.Popen([sys.executable, "-B", "-m", "research.audits.doc210.live_worker", shm.name, str(os.getpid()), MYROOT, "9482"],
                                 env=env, cwd=ROOT, creationflags=flags, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while not B.get(buf, B.HEART) and child.poll() is None and time.monotonic() - t < 90: time.sleep(.02)
        took = time.monotonic() - t; ok = bool(B.get(buf, B.HEART))
        B.put(buf, B.STOP, 1)
        try: child.wait(timeout=30)
        except subprocess.TimeoutExpired: pass
        del buf
        return took, ok
    finally:
        for p in busy: p.kill()
        if child is not None and child.poll() is None: child.kill(); child.wait(timeout=10)
        try: shm.close()
        finally: shm.unlink()
print("logical processors:", os.cpu_count())
for load in (0, 0, os.cpu_count(), 2 * os.cpu_count()):
    took, ok = once(load)
    print(f"busy processes at normal priority {load:2d}: first heartbeat after {took:5.1f} s" + ("" if ok else " (never came in 90 s)") + ("  -> OVER the 12 s limit: the engine would drop the comparison for the day" if took > 12 else ""))
