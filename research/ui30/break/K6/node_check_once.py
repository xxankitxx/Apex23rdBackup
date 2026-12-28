"""Does the recorder try again when `node --version` is slow once? The REAL Recorder.run on my own tree and port; only the
one call is made slow (it raises the TimeoutExpired that subprocess raises after its 3 s), then it is healthy again."""
import os, subprocess, sys, tempfile, time
os.environ.update(APEX_DATA=tempfile.mkdtemp(prefix="k6_nc_"), APEX_PORT="9466", APEX_LAUNCH_MODE="live")
sys.path.insert(0, sys.argv[1])
from apex import evidence_recorder as er
from apex.table import StateBlob, Table
t, b = Table(create=True), StateBlob(create=True)
calls = []
real = subprocess.check_output
def slow(*a, **k):
    calls.append(round(time.monotonic() - T0, 1))
    if len(calls) == 1: raise subprocess.TimeoutExpired(a[0], k.get("timeout"))
    return real(*a, **k)
er.subprocess.check_output = slow
T0 = time.monotonic()
r = er.Recorder(lambda k, m: print(f"  {time.monotonic()-T0:5.1f} s  log {k}: {m}", flush=True))
r.start()
for _ in range(int(sys.argv[2])):
    time.sleep(5); print(f"  {time.monotonic()-T0:5.1f} s  status {r.status} · checks of Node {len(calls)} · recorder thread alive {r.thread.is_alive()}", flush=True)
    if r.status == "running": break
r.stop(); t.close(); b.close(); t.unlink(); b.unlink()
