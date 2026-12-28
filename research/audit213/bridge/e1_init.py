"""Audit 213 / bridge. Time Link.__init__, the worker's first heartbeat and close().
Own port 9487, own data folder inside research/audit213/bridge/run. No engine, no feed.
usage: python e1_init.py <tag> [hang|kill|noframes]"""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
tag = sys.argv[1]
what = sys.argv[2] if len(sys.argv) > 2 else "noframes"
data = HERE / "run" / ("data_" + tag)
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"))
sys.path.insert(0, "D:/ApexOptions")
os.chdir("D:/ApexOptions")
import psutil
from apex import config
assert config.PORT == 9487 and Path(config.DATA_DIR).resolve() == data.resolve()
from research.audits.doc210 import live_bridge as B


def log(m):
    print("ENGINE-LOG", m, flush=True)


def tree(pid):
    try:
        host = psutil.Process(pid)
        return [host] + host.children(recursive=True)
    except psutil.Error:
        return []


def show(procs, label):
    for p in procs:
        try:
            with p.oneshot():
                ct = p.cpu_times()
                print(f"  [{label}] pid {p.pid} {p.name()} nice {p.nice()} rss {p.memory_info().rss / 2**20:.1f} MiB "
                      f"cpu {ct.user + ct.system:.2f} s exe {p.exe()}", flush=True)
        except psutil.Error as exc:
            print(f"  [{label}] pid {p.pid} gone ({type(exc).__name__})", flush=True)


print("python", sys.executable, "| base", getattr(sys, "_base_executable", None), "| my pid", os.getpid(), flush=True)
c0, w0, t0 = time.process_time(), time.perf_counter(), time.thread_time()
link = B.Link(config, log)
c1, w1, t1 = time.process_time(), time.perf_counter(), time.thread_time()
print(f"INIT wall {1e3 * (w1 - w0):.1f} ms | process CPU {1e3 * (c1 - c0):.1f} ms | thread CPU {1e3 * (t1 - t0):.1f} ms", flush=True)
print("mapping", link.shm.name, "bytes", link.shm.size, "| worker Popen pid", link.proc.pid, flush=True)
birth = time.monotonic()
beat = None
while time.monotonic() - birth < 90:
    if B.get(link.buf, B.HEART):
        beat = time.monotonic() - birth
        break
    if link.proc.poll() is not None:
        print("worker exited early, code", link.proc.returncode, flush=True)
        break
    time.sleep(0.01)
procs = tree(link.proc.pid)
print(f"FIRST HEARTBEAT after {beat if beat is None else round(beat, 2)} s wall (the engine drops the comparison at 12 s)", flush=True)
show(procs, "at first heartbeat")
print("files:", sorted(str(p.relative_to(data)) for p in data.rglob("*") if p.is_file()), flush=True)

if what == "kill":
    # the parent of this script kills this process hard; say what to watch and wait
    print("WAITING-TO-BE-KILLED", os.getpid(), link.shm.name, " ".join(str(p.pid) for p in procs), flush=True)
    time.sleep(120)
    sys.exit(0)

if what == "hang":
    # a worker that does not answer the stop mark: suspend the whole worker tree, then close()
    for p in procs:
        p.suspend()
    print("worker tree suspended (it cannot see STOP)", flush=True)

w0 = time.perf_counter()
err = None
try:
    link.close()
except Exception as exc:
    err = f"{type(exc).__name__}: {exc}"
w1 = time.perf_counter()
print(f"CLOSE wall {w1 - w0:.2f} s | raised {err} | worker returncode {link.proc.returncode}", flush=True)
time.sleep(1.0)
left = [p for p in procs if p.is_running() and p.status() != psutil.STATUS_ZOMBIE]
show(left, "still alive 1 s after close")
if what == "hang":
    for p in left:
        try:
            p.resume()
        except psutil.Error:
            pass
    time.sleep(3.0)
    left = [p for p in procs if p.is_running()]
    show(left, "still alive 3 s after resume")
    for p in left:
        try:
            p.kill()
            print("  killed my own leftover worker", p.pid, flush=True)
        except psutil.Error:
            pass
from multiprocessing import shared_memory
try:
    probe = shared_memory.SharedMemory(name=link.shm.name, create=False, track=False)
    probe.close()
    print("MAPPING STILL OPEN after close:", link.shm.name, flush=True)
except FileNotFoundError:
    print("mapping released", flush=True)
print("files:", sorted(str(p.relative_to(data)) for p in data.rglob("*") if p.is_file()), flush=True)
