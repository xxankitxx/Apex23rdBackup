"""Audit 213 / bridge. Link.__init__ five times (the worker is killed at once, it is mine), then one worker
that is told of a fault after it is up: what does it print into the engine's console (inherited stdout/stderr)?"""
import os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "data_init"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"))
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import psutil
from apex import config
from research.audits.doc210 import live_bridge as B
rows = []
for k in range(5):
    c0, w0, t0 = time.process_time(), time.perf_counter(), time.thread_time()
    link = B.Link(config, print)
    rows.append((1e3 * (time.perf_counter() - w0), 1e3 * (time.process_time() - c0)))
    for q in [psutil.Process(link.proc.pid)] + psutil.Process(link.proc.pid).children(recursive=True):
        try: q.kill()
        except psutil.Error: pass
    link.proc.wait(timeout=10); link._release(); time.sleep(0.3)
print(sys.executable)
print("Link.__init__ wall ms:", [round(a, 1) for a, _ in rows], "| process CPU ms (15.6 ms clock ticks):", [round(b, 1) for _, b in rows])
print("env passed to the worker differs from the engine's only by:", "OPENBLAS_NUM_THREADS, OMP_NUM_THREADS, MKL_NUM_THREADS = 1")
if len(sys.argv) > 1:
    link = B.Link(config, print)
    while not B.get(link.buf, B.HEART) and link.proc.poll() is None: time.sleep(0.05)
    print("--- worker up; now the engine marks a fault (ring full). Everything below this line until 'worker exit' was printed by the WORKER into this console:", flush=True)
    link.fail(1)
    try: code = link.proc.wait(timeout=60)
    except Exception as exc: code = repr(exc)
    print("--- worker exit code", code, flush=True)
    link.close()
