"""Final proof of the new screen (26 Dec 2026), run by the coordinator after the last mend.
  py I N    : every Python test file that touches a file changed on 25 Dec (tester K6's list) and every test file
              written or changed since, one file at a time, shard I of N, own APEX_PORT; writes final/py_I.txt
  late      : the Python files that read the page's own files (run after the last page install); final/py_late.txt
  node      : every node test once; final/node.txt
  again F.. : the named files once more, alone, with a long limit; final/again.txt
Nothing here starts the engine, a replay or the gateway on a live port."""
import json, os, pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/ui30/final"
LATE = ["tests/test_live_card_25dec.py", "tests/test_page_scripts.py", "tests/test_page_25dec.py", "tests/test_ui_layout.py"]
SKIP_NODE = {"live187_flicker_measure.cjs", "live_card_25dec_states.js"}   # helpers, not tests (K6)

def py_list():
    L = set(k for k in json.load(open(R / "research/ui30/break/K6/tests_touching.json")) if k.endswith(".py"))
    cut = time.mktime((2026, 12, 25, 0, 0, 0, 0, 0, -1))
    L |= set(p.relative_to(R).as_posix() for p in (R / "tests").glob("test*.py") if p.stat().st_mtime > cut)
    return sorted(k for k in L if (R / k).exists() and k not in LATE)

def run_py(files, name, port, limit):
    env = dict(os.environ, APEX_PORT=str(port), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    out = open(W / name, "w", encoding="utf-8"); (W / "fails").mkdir(exist_ok=True)
    for k in files:
        t = time.time()
        p = subprocess.Popen([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--no-header", k], cwd=R, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        try: o, _ = p.communicate(timeout=limit); code = p.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); o, code = p.communicate()[0], "TIMEOUT"
        fails = re.findall(r"^(?:FAILED|ERROR) (.*)$", o or "", re.M)
        last = [x for x in (o or "").strip().splitlines() if x.strip()][-1:] or [""]
        out.write(f"{'ok  ' if code == 0 else 'none' if code == 5 else 'FAIL'} {code} {time.time()-t:5.0f}s {k}: {last[0][:160]}\n")
        for f in fails: out.write(f"       {f[:300]}\n")
        if code not in (0, 5): (W / "fails" / (pathlib.Path(k).stem + ".txt")).write_text((o or "")[-6000:], "utf-8")
        out.flush()
    out.write("done\n"); out.close()

mode = sys.argv[1]
if mode == "py":
    i, n = int(sys.argv[2]), int(sys.argv[3]); run_py(py_list()[i::n], f"py_{i}.txt", 9471 + i, 600)
elif mode == "late":
    run_py([k for k in LATE if (R / k).exists()], "py_late.txt", 9475, 900)
elif mode == "again":
    run_py(sys.argv[2:], "again.txt", 9476, 1500)
elif mode == "count":
    print(len(py_list()), "python files;", len([p for p in list((R/'tests').glob('*.cjs')) + list((R/'tests/js').glob('*.js')) if p.name not in SKIP_NODE]), "node files")
elif mode == "node":
    L = [R / x for x in sys.argv[2:]] or sorted(list((R / "tests").glob("*.cjs")) + list((R / "tests/js").glob("*.js")))
    out = open(W / ("node_again.txt" if sys.argv[2:] else "node.txt"), "w", encoding="utf-8")
    for p in L:
        if p.name in SKIP_NODE: continue
        t = time.time()
        try:
            r = subprocess.run(["node", str(p.relative_to(R))], cwd=R, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
            code, tail = r.returncode, " | ".join((r.stdout + r.stderr).strip().splitlines()[-2:])[-300:]
        except subprocess.TimeoutExpired: code, tail = "TIMEOUT", ""
        out.write(f"{'ok  ' if code == 0 else 'FAIL'} {code} {time.time()-t:5.1f}s {p.name}: {tail}\n"); out.flush()
    out.write("done\n"); out.close()
