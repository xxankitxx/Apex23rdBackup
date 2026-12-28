"""launcher_v: the start's heavy-jobs check against a worker started the way the engine starts it.
Uses the REAL run_apex.busy_python (real PowerShell query) and the real filter of run_apex.py:482.
Children are started in the supervisor's order with its priority flags. Nothing is written outside this folder."""
import json, os, signal, subprocess, sys, threading, time
ROOT = r"D:\ApexOptions"
HERE = os.path.dirname(os.path.abspath(__file__))
RIG = os.path.join(HERE, "rig")
os.environ.update(APEX_PORT="9497", APEX_DATA=os.path.join(HERE, "data_tmp"), APEX_LAUNCH_MODE="check",
                  PYTHONDONTWRITEBYTECODE="1")
sys.path.insert(0, ROOT)
import run_apex

def kill(pid):
    try:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, timeout=15)
    except Exception:
        pass

def one(tag, py, n, markers=False):
    stamp = os.path.join(HERE, f"stamp_{tag}_{n}.json")
    if os.path.exists(stamp):
        os.remove(stamp)
    env = dict(os.environ)
    hi = run_apex.spawn_flags("apex.engine_main", "live")
    t0 = time.time()
    feed = subprocess.Popen([py, "-B", "-c", "import apex.feed_breeze, time; time.sleep(40)"], cwd=ROOT, env=env, creationflags=hi)
    eng = subprocess.Popen([py, "-B", os.path.join(HERE, "eng_standin.py"), stamp, RIG], cwd=ROOT, env=env, creationflags=hi)
    gw = subprocess.Popen([py, "-B", "-c", "import apex.gateway, time; time.sleep(40)"], cwd=ROOT, env=env)
    own = {feed.pid, eng.pid, gw.pid}
    marks, stop = [], threading.Event()
    def mark():
        k = 0
        while not stop.is_set():
            p = subprocess.Popen([sys.executable, "-B", "-S", "-E", "-c", "import time; time.sleep(20)", f"vmark{k}"],
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            marks.append((k, time.time() - t0, p)); k += 1
            stop.wait(0.3)
    if markers:
        threading.Thread(target=mark, daemon=True).start()
    q0 = time.time()
    others = run_apex.busy_python(own)                       # the real query
    q1 = time.time()
    stop.set()
    heavy = [c for _, c in others or [] if any(k in c for k in ("replay", "pytest", "research", "batch"))]   # run_apex.py:482
    mine = [c for c in heavy if "wnsm_verifier" in c]
    for _ in range(300):                                     # wait for the stand-in engine to reach its worker start
        if os.path.exists(stamp) and os.path.getsize(stamp):
            break
        time.sleep(0.1)
    try:
        st = json.load(open(stamp))
    except Exception:
        st = {}
    out = {"tag": tag, "run": n, "query_started_s": round(q0 - t0, 2), "query_returned_s": round(q1 - t0, 2),
           "engine_imported_s": round(st.get("imported", 0) - t0, 2) if st else None,
           "worker_started_s": round(st.get("worker", 0) - t0, 2) if st else None,
           "others": None if others is None else len(others), "heavy_all": len(heavy), "worker_lines_in_warning": len(mine),
           "line": mine[0] if mine else ""}
    if markers:
        seen = [k for k, _, _ in marks if any(f"vmark{k}" == c.split()[-1] for _, c in others or [])]
        out["markers"] = len(marks)
        out["last_marker_listed_s"] = round(max((t for k, t, _ in marks if k in seen), default=-1), 2)
        out["first_marker_not_listed_s"] = round(min((t for k, t, _ in marks if k not in seen), default=-1), 2)
    for p in (feed, eng, gw):
        kill(p.pid)
    if st.get("worker_pid"):
        kill(st["worker_pid"])
    for _, _, p in marks:
        kill(p.pid)
    return out

if __name__ == "__main__":
    tag, n, markers = sys.argv[1], int(sys.argv[2]), len(sys.argv) > 3
    py = sys.executable if tag == "system" else os.path.join(ROOT, ".venv", "Scripts", "python.exe")
    for i in range(n):
        r = one(tag, py, i, markers)
        print(json.dumps(r), flush=True)
        time.sleep(1.0)
