"""live_worker._write gives up after 6 tries 15 ms apart. A reader or virus scanner holding the report for longer ends the
worker (the exception leaves serve(), status Interrupted). apex.fsutil.replace waits inside a time budget instead."""
import os, sys, threading, time
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
os.environ["APEX_PORT"] = "9481"
from pathlib import Path
from research.audits.doc210 import live_worker as w
p = Path(ROOT, "research/audit213/engine/lock_demo.json")
p.write_bytes(b"old")
def hold(seconds):
    with open(p, "rb") as f:          # an ordinary Windows read handle, as the gateway's read_bytes or a scanner has
        time.sleep(seconds)
for held in (0.05, 0.30):
    t = threading.Thread(target=hold, args=(held,)); t.start(); time.sleep(0.01)
    t0 = time.perf_counter()
    try:
        w._write(p, b"new")
        print(f"file held {held*1000:.0f} ms -> written after {(time.perf_counter()-t0)*1000:.0f} ms")
    except Exception as e:
        print(f"file held {held*1000:.0f} ms -> {type(e).__name__} after {(time.perf_counter()-t0)*1000:.0f} ms: the worker would stop here")
    t.join()
for f in (p, p.with_suffix(".json.tmp")):
    try: os.remove(f)
    except OSError: pass
