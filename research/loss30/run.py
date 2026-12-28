"""Queue: runs your script when one of the few places is free, so 27 agents cannot fill the memory.
    py -3.13 -B research/loss30/run.py path/to/script.py [arguments]
Waits for a place, runs at low priority, stops the script after 240 s or above 1100 MB. Use it for EVERY python script. Give the Bash call timeout 600000."""
import msvcrt, os, subprocess, sys, time, random
from pathlib import Path
import psutil
D = Path(__file__).with_name("slots"); PLACES = 7; f = None; t0 = time.time()
while f is None:
    for i in range(PLACES):
        h = open(D / f"{i}.lock", "a+"); h.seek(0)
        try: msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1); f = h; break
        except OSError: h.close()
    if f is None or psutil.virtual_memory().available < 1.3e9:
        if f: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1); f.close(); f = None
        if time.time() - t0 > 330: sys.exit("QUEUE: no place in 330 s, call again")
        time.sleep(1 + random.random())
env = dict(os.environ, OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", MKL_NUM_THREADS="2", LOKY_MAX_CPU_COUNT="2", PYTHONIOENCODING="utf8")
p = subprocess.Popen([sys.executable, "-B", *sys.argv[1:]], env=env, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS); q = psutil.Process(p.pid); s = time.time(); peak = 0
while p.poll() is None:
    time.sleep(.3)
    try: peak = max(peak, q.memory_info().rss)
    except psutil.Error: break
    if peak > 1.1e9 or time.time() - s > 240: p.kill(); print("QUEUE: STOPPED,", "too much memory" if peak > 1.1e9 else "over 240 s: split it"); break
print(f"[waited {s-t0:.0f} s, ran {time.time()-s:.0f} s, {peak/1e6:.0f} MB]"); sys.exit(p.wait())
