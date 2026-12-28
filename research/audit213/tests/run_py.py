"""Audit 213 "tests": Python test files, one at a time, APEX_PORT 9486, each under 4 minutes.
Order: files modified since Sat 26 Dec 10:20, then files that name run_apex.py, feed_breeze, gateway, engine_main.
Writes only research/audit213/tests/py.txt and py_fails/. Stops starting new files at the deadline (HH:MM argument)."""
import os, pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/tests"
deadline = sys.argv[1] if len(sys.argv) > 1 else "03:58"
SLOW = {"tests/test_newbooks_engine_17dec.py"}          # 259 s on Sat 26 Dec: over the 4 minute limit, not run
first = ["tests/test172_probes.py", "tests/test_avwap202.py", "tests/test_forecast_repairs.py"]
def naming(word):
    return sorted(p.relative_to(R).as_posix() for p in (R / "tests").glob("test*.py") if word in p.read_text("utf-8", "replace"))
groups = [("modified", first), ("run_apex", naming("run_apex")), ("feed_breeze", naming("feed_breeze")),
          ("gateway", naming("gateway")), ("engine_main", naming("engine_main"))]
seen = set(); order = []
for g, L in groups:
    for k in L:
        if k not in seen and k not in SLOW: seen.add(k); order.append((g, k))
(W / "py_list.txt").write_text("\n".join(f"{g} {k}" for g, k in order) + "\nnot run (over 4 min on 26 Dec): " + ", ".join(sorted(SLOW)) + "\n", "utf-8")
env = dict(os.environ, APEX_PORT="9486", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
out = open(W / "py.txt", "w", encoding="utf-8"); (W / "py_fails").mkdir(exist_ok=True)
for g, k in order:
    if time.strftime("%H:%M") >= deadline: out.write(f"NOT RUN (deadline {deadline}) {g} {k}\n"); out.flush(); continue
    t = time.time()
    p = subprocess.Popen([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--no-header", k], cwd=R, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try: o, _ = p.communicate(timeout=235); code = p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); o, code = p.communicate()[0], "TIMEOUT"
    fails = re.findall(r"^(?:FAILED|ERROR) (.*)$", o or "", re.M)
    last = [x for x in (o or "").strip().splitlines() if x.strip()][-1:] or [""]
    out.write(f"{'ok  ' if code == 0 else 'none' if code == 5 else 'FAIL'} {code} {time.time()-t:5.0f}s {g:11s} {k}: {last[0][:160]}\n")
    for f in fails: out.write(f"       {f[:300]}\n")
    if code not in (0, 5): (W / "py_fails" / (pathlib.Path(k).stem + ".txt")).write_text((o or "")[-9000:], "utf-8")
    out.flush()
out.write("done\n"); out.close()
