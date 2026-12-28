"""E4: live_worker._write while another handle holds the target, and the proposed mend beside it."""
import os
import threading
import time
from pathlib import Path

import _env

_env.private("lock")
from research.audits.doc210 import live_worker  # noqa: E402
from apex import fsutil  # noqa: E402

folder = Path(_env.HERE) / "wdata" / "lock"
folder.mkdir(parents=True, exist_ok=True)


def mended(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    fsutil.replace(str(tmp), str(path))


def hold(path, seconds, ready):
    with open(path, "rb"):
        ready.set()
        time.sleep(seconds)


def attempt(write, held):
    path = folder / "comparison.html"
    path.write_bytes(b"old")
    ready = threading.Event()
    th = threading.Thread(target=hold, args=(path, held, ready))
    th.start()
    ready.wait()
    t0 = time.perf_counter()
    try:
        write(path, b"new")
        res = "written"
    except Exception as exc:
        res = type(exc).__name__ + " raised: the worker's serve() would end here"
    ms = (time.perf_counter() - t0) * 1000
    th.join()
    return f"{res} after {ms:.0f} ms (file now {path.read_bytes()!r})"


for held in (0.05, 0.3, 1.5):
    print(f"held {held*1000:.0f} ms | as it stands: {attempt(live_worker._write, held)}")
    print(f"held {held*1000:.0f} ms | mended      : {attempt(mended, held)}")
print(f"held 3500 ms | mended      : {attempt(mended, 3.5)}")
for p in folder.glob("*.tmp"):
    os.remove(p)
