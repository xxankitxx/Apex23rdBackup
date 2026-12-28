"""Audit 213 (launcher): seconds to import the three live modules under each Python (throwaway data folder)."""
import os, subprocess, sys, tempfile, time
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, APEX_DATA=tmp, APEX_LAUNCH_MODE="check", APEX_PORT="9483", PYTHONDONTWRITEBYTECODE="1")
    for i in (1, 2, 3):
        for tag, exe in (("system", sys.executable), (".venv ", r"D:\ApexOptions\.venv\Scripts\python.exe")):
            t = time.perf_counter()
            r = subprocess.run([exe, "-B", "-c", "import apex.engine_main, apex.feed_breeze, apex.gateway"], cwd=r"D:\ApexOptions",
                               env=env, capture_output=True, text=True)
            print(f"run {i} {tag}: {time.perf_counter() - t:5.1f} s, exit {r.returncode}", (r.stderr or "").strip()[-150:].replace("\n", " ") if r.returncode else "")
