"""Final proof before the live session of 28 Dec 2026, run by the coordinator after the last mend.
  all I N   : EVERY tests/test*.py, one file at a time, shard I of N, own APEX_PORT (9461+I); writes final/py_I.txt
  node      : every node test once; final/node.txt
  again F.. : the named Python files once more, alone, with a long limit; final/again.txt
  sum       : counts over the files written by the modes above
Nothing here starts the engine, a replay or the gateway on a live port."""
import os, pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/final"
SKIP_NODE = {"live187_flicker_measure.cjs", "live_card_25dec_states.js"}                 # helpers, not tests
NEED_ARG = {"forecast_headline_test.js", "voice_card_test.js"}                           # helpers run by Python tests, need a path


def run_py(files, name, port, limit):
    env = dict(os.environ, APEX_PORT=str(port), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    out = open(W / name, "w", encoding="utf-8"); (W / "fails").mkdir(exist_ok=True)
    for k in files:
        t = time.time()
        p = subprocess.Popen([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--no-header", k], cwd=R, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        try:
            o, _ = p.communicate(timeout=limit); code = p.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); o, code = p.communicate()[0], "TIMEOUT"
        fails = re.findall(r"^(?:FAILED|ERROR) (.*)$", o or "", re.M)
        last = [x for x in (o or "").strip().splitlines() if x.strip()][-1:] or [""]
        out.write(f"{'ok  ' if code == 0 else 'none' if code == 5 else 'FAIL'} {code} {time.time()-t:5.0f}s {k}: {last[0][:160]}\n")
        for f in fails:
            out.write(f"       {f[:300]}\n")
        if code not in (0, 5):
            (W / "fails" / (pathlib.Path(k).stem + ".txt")).write_text((o or "")[-8000:], "utf-8")
        out.flush()
    out.write("done\n"); out.close()


mode = sys.argv[1]
if mode == "all":
    i, n = int(sys.argv[2]), int(sys.argv[3])
    L = sorted(p.relative_to(R).as_posix() for p in (R / "tests").glob("test*.py"))
    run_py(L[i::n], f"py_{i}.txt", 9461 + i, 600)
elif mode == "again":
    run_py(sys.argv[2:], "again.txt", 9469, 1500)
elif mode == "node":
    L = [R / x for x in sys.argv[2:]] or sorted(list((R / "tests").glob("*.cjs")) + list((R / "tests/js").glob("*.js")))
    out = open(W / ("node_again.txt" if sys.argv[2:] else "node.txt"), "w", encoding="utf-8")
    for p in L:
        if p.name in SKIP_NODE or p.name in NEED_ARG:
            continue
        t = time.time()
        try:
            r = subprocess.run(["node", str(p.relative_to(R))], cwd=R, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=600)
            code, tail = r.returncode, " | ".join((r.stdout + r.stderr).strip().splitlines()[-2:])[-300:]
        except subprocess.TimeoutExpired:
            code, tail = "TIMEOUT", ""
        out.write(f"{'ok  ' if code == 0 else 'FAIL'} {code} {time.time()-t:5.1f}s {p.name}: {tail}\n"); out.flush()
    out.write("done\n"); out.close()
elif mode == "sum":
    tot = dict(ok=0, none=0, FAIL=0); passed = 0; unfinished = []
    for f in sorted(W.glob("py_*.txt")) + [W / "node.txt"]:
        if not f.exists():
            continue
        T = f.read_text("utf-8").splitlines()
        if not T or T[-1] != "done":
            unfinished.append(f.name)
        c = dict(ok=0, none=0, FAIL=0)
        for x in T:
            k = x[:4].strip()
            if k in c:
                c[k] += 1
                m = re.search(r"(\d+) passed", x)
                passed += int(m.group(1)) if m and f.name.startswith("py_") else 0
        print(f"{f.name}: ok {c['ok']}, no tests {c['none']}, FAILED {c['FAIL']}")
        for x in T:
            if x.startswith("FAIL") or x.startswith("       "):
                print("   " + x[:260])
        for k in tot:
            tot[k] += c[k]
    print(f"TOTAL files ok {tot['ok']}, no tests {tot['none']}, FAILED {tot['FAIL']}; single Python checks passed {passed}"
          + (f"; NOT FINISHED: {unfinished}" if unfinished else ""))
