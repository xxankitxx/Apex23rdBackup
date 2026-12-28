"""Audit 213 "tests": the Python files not reached in the first run (feed_breeze, gateway, engine_main readers), shortest first
by their time on 26 Dec, one at a time, APEX_PORT 9486, under 4 minutes each. Appends to py2.txt; stops starting at the deadline."""
import os, pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/tests"; deadline = sys.argv[1]
done = set(re.findall(r"(tests/\S+?\.py):", (W / "py_global.txt").read_text("utf-8")))
sat = {}
for f in ("py_0.txt", "py_1.txt", "py_2.txt", "py_late.txt"):
    for l in open(R / "research/ui30/final" / f, encoding="utf-8"):
        m = re.match(r"\S+\s+\S+\s+(\d+)s (tests/\S+?):", l)
        if m: sat[m.group(2)] = int(m.group(1))
order = [('page', k) for k in sys.argv[2:]]
for word in ("feed_breeze", "gateway", "engine_main"):
    L = [p.relative_to(R).as_posix() for p in (R / "tests").glob("test*.py") if word in p.read_text("utf-8", "replace")]
    for k in sorted(L, key=lambda k: sat.get(k, 999)):
        if k not in done and k not in [x[1] for x in order] and sat.get(k, 0) < 200: order.append((word, k))
(W / "py2_list.txt").write_text("\n".join(f"{g} {sat.get(k, '?')}s {k}" for g, k in order), "utf-8")
env = dict(os.environ, APEX_PORT="9486", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
out = open(W / "py2.txt", "a", encoding="utf-8"); (W / "py_fails").mkdir(exist_ok=True)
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
