"""Audit 213 "tests": the same test files on the interpreter the Windows launcher starts (.venv, made 28 Dec 02:03).
.venv has no pytest; nothing is installed: pytest is borrowed by putting the global site-packages LAST on sys.path,
so every package the venv has (numpy, scipy, pandas, scikit-learn, engineio, socketio, fastapi ...) wins.
One file at a time, APEX_PORT 9486, each under 4 minutes. Writes research/audit213/tests/venv.txt and venv_fails/."""
import os, pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/tests"
deadline = sys.argv[1]; files = sys.argv[2:]
G = r"C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\Lib\site-packages"
boot = ("import sys; sys.path.append(%r); import numpy, pytest; "
        "print('interpreter', sys.prefix, 'numpy', numpy.__version__, numpy.__file__); "
        "sys.exit(pytest.main(['-p', 'no:cacheprovider', '-q', '--no-header', sys.argv[1]]))" % G)
env = dict(os.environ, APEX_PORT="9486", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1",
           PYTHONIOENCODING="utf-8", PYTHONNOUSERSITE="1", PYTHONUTF8="1"); env.pop("PYTHONPATH", None)
out = open(W / "venv.txt", "a", encoding="utf-8"); (W / "venv_fails").mkdir(exist_ok=True)
for k in files:
    if time.strftime("%H:%M") >= deadline: out.write(f"NOT RUN (deadline {deadline}) {k}\n"); out.flush(); continue
    t = time.time()
    p = subprocess.Popen([str(R / ".venv/Scripts/python.exe"), "-c", boot, k], cwd=R, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try: o, _ = p.communicate(timeout=235); code = p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); o, code = p.communicate()[0], "TIMEOUT"
    fails = re.findall(r"^(?:FAILED|ERROR) (.*)$", o or "", re.M)
    last = [x for x in (o or "").strip().splitlines() if x.strip()][-1:] or [""]
    first = [x for x in (o or "").splitlines() if x.startswith("interpreter")][:1] or [""]
    out.write(f"{'ok  ' if code == 0 else 'none' if code == 5 else 'FAIL'} {code} {time.time()-t:5.0f}s {k}: {last[0][:150]} [{first[0][-70:]}]\n")
    for f in fails: out.write(f"       {f[:300]}\n")
    if code not in (0, 5): (W / "venv_fails" / (pathlib.Path(k).stem + ".txt")).write_text((o or "")[-12000:], "utf-8")
    out.flush()
out.write("done\n"); out.close()
