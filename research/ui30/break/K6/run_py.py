"""Every Python test file that touches a changed file, one file at a time, 240 s each. Writes py_tests.txt as it goes."""
import json, os, pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[4]; W = R / "research/ui30/break/K6"
L = [k for k in json.load(open(W / "tests_touching.json")) if k.endswith(".py")]
first = ["tests/test_install.py", "tests/test_page_25dec.py", "tests/test_ui_layout.py", "tests/test_live_card_25dec.py", "tests/test_voice_13nov.py", "tests/test_recorder_24dec.py", "tests/test_readings_log_24dec.py", "tests/test_c5_commentary.py"]
key = lambda k: (0 if k in first else 1 if "25dec" in k else 2 if "24dec" in k or "23dec" in k else 3, k)
L = sorted(L, key=key)
if len(sys.argv) > 2: L = sys.argv[2:]
env = dict(os.environ, APEX_PORT=os.environ.get("K6_TEST_PORT", "9466"), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
out = open(W / (sys.argv[1] if len(sys.argv) > 1 else "py_tests.txt"), "a", encoding="utf-8")
for k in L:
    t = time.time(); T = 420 if len(sys.argv) <= 2 else 900
    p = subprocess.Popen([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--no-header", "-x" if False else "-q", k], cwd=R, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try: o, _ = p.communicate(timeout=T); code = p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); o, code = p.communicate()[0], "TIMEOUT"
    fails = re.findall(r"^(?:FAILED|ERROR) (.*)$", o, re.M)
    last = [x for x in o.strip().splitlines() if x.strip()][-1:] or [""]
    out.write(f"{'ok  ' if code == 0 else 'none' if code == 5 else 'FAIL'} {code} {time.time()-t:5.0f}s {k}: {last[0][:160]}\n")
    for f in fails: out.write(f"       {f[:300]}\n")
    if code not in (0, 5): (W / "fails").mkdir(exist_ok=True); (W / "fails" / (pathlib.Path(k).stem + ".txt")).write_text(o[-6000:], "utf-8")
    out.flush()
out.write("done\n")
