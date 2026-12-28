"""E4, the whole chain: a real worker in my folder, its report file held open while it saves, then what the engine says."""
import json
import time
from pathlib import Path

import _env

data = _env.private("chain")
import psutil  # noqa: E402
from apex import config  # noqa: E402
from research.audits.doc210.live_bridge import Link, get, HEART  # noqa: E402
from research.audits.doc210.live_worker import folder  # noqa: E402
from research.audits.doc210.test_live_session import observation  # noqa: E402

logs = []
link = Link(config, logs.append)
pid = link.proc.pid
try:
    t0 = time.monotonic()
    while not get(link.buf, HEART) and link.proc.poll() is None and time.monotonic() - t0 < 40:
        time.sleep(.05)
    root = folder(Path(data), config.PORT)
    token = (root / "current.txt").read_text("ascii")
    path = root / token / "comparison.json"
    while not path.exists() and time.monotonic() - t0 < 40:
        time.sleep(.05)
    print("worker up after %.1f s, first report status: %s" % (time.monotonic() - t0, json.loads(path.read_bytes())["status"]))
    t = config.now_ist()
    e = observation(t.timestamp())
    e.day = t.date().isoformat()
    held = time.monotonic()
    with open(path, "rb"):                       # a reader or a virus scan on the report file
        link.after_step(e, True, time.perf_counter())
        assert link.seq == 1 and not link.paused, link.detail
        while link.proc.poll() is None and time.monotonic() - held < 10:
            time.sleep(.02)
    print("file held %.2f s | worker exit code: %s" % (time.monotonic() - held, link.proc.poll()))
    link.after_step(e, True, time.perf_counter() + 2)   # the engine's next once-a-second look at the worker
    print("engine side: paused", link.paused, "| engine log:", logs)
    print("report now says:", json.loads(path.read_bytes())["status"],
          "| worker_error.txt last line:", (path.parent / "worker_error.txt").read_text("utf-8").strip().splitlines()[-1][:150])
finally:
    link.close()
print("worker still running:", psutil.pid_exists(pid))
