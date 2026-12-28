"""E1 (second process) and E9 (folders left behind): one real Link start, in my folder, on my port. Then closed."""
import os
import time

import _env

data = _env.private("link")
import psutil  # noqa: E402
from apex import config  # noqa: E402
from research.audits.doc210.live_bridge import Link, get, HEART, FAULT  # noqa: E402

logs = []
t0 = time.monotonic()
link = Link(config, logs.append)
pid = link.proc.pid
try:
    while not get(link.buf, HEART) and link.proc.poll() is None and time.monotonic() - t0 < 40:
        time.sleep(.05)
    beat = time.monotonic() - t0
    p = psutil.Process(pid)
    print(f"second process pid {pid} | {' '.join(p.cmdline()[1:5])} ... | class {p.nice()} | "
          f"memory {p.memory_info().rss / 2**20:.0f} MiB | shared buffer {link.shm.size / 2**20:.0f} MiB")
    print(f"first heartbeat after {beat:.1f} s (the engine gives up at 12 s) | worker alive {link.proc.poll() is None}")
finally:
    link.close()
print("after close: exit code", link.proc.returncode, "| still running:", psutil.pid_exists(pid),
      "| fault", get(bytearray(8), 0))
root = os.path.join(data, f"shadow24_{config.PORT}")
for base, dirs, files in os.walk(root):
    print("left:", os.path.relpath(base, data), "| folders", dirs, "| files", files)
