"""launcher_v: (1) a process started the way the engine starts its worker, alive BEFORE the list is read: does the real
query list it and the real filter of run_apex.py:482 count it?  (2) the proposed fix on a COPY of run_apex.py."""
import os, subprocess, sys, time, types
ROOT = r"D:\ApexOptions"
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.update(APEX_PORT="9497", APEX_DATA=os.path.join(HERE, "data_tmp"), APEX_LAUNCH_MODE="check", PYTHONDONTWRITEBYTECODE="1")
sys.path.insert(0, ROOT)
import run_apex
src = open(os.path.join(ROOT, "run_apex.py"), encoding="utf-8").read()
old = ('    return [(pid, cmd[:160]) for pid, cmd in rows\n'
       '            if pid not in own_pids and pid != os.getpid() and "run_apex" not in cmd]')
new = ('    return [(pid, cmd[:160]) for pid, cmd in rows\n'
       '            if pid not in own_pids and pid != os.getpid() and "run_apex" not in cmd\n'
       '            and "doc210.live_worker" not in cmd]')
print("old text found in run_apex.py:", src.count(old), "time(s)")
fixed = types.ModuleType("run_apex_fixed")
fixed.__file__ = os.path.join(ROOT, "run_apex.py")
exec(compile(src.replace(old, new), "run_apex_fixed.py", "exec"), fixed.__dict__)

def heavy_of(others):
    return [c for _, c in others or [] if any(k in c for k in ("replay", "pytest", "research", "batch"))]

for tag, py in (("system", sys.executable), ("venv", os.path.join(ROOT, ".venv", "Scripts", "python.exe"))):
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    w = subprocess.Popen([py, "-B", "-m", "research.audits.doc210.live_worker", "wnsm_verifier", "4242",
                          r"D:\ApexOptions\data", "8780"], cwd=os.path.join(HERE, "rig"), creationflags=flags,
                         stdin=subprocess.DEVNULL)
    time.sleep(1.5)
    a = run_apex.busy_python({4242})
    b = fixed.busy_python({4242})
    ha, hb = heavy_of(a), heavy_of(b)
    mine_a = [c for c in ha if "wnsm_verifier" in c]; mine_b = [c for c in hb if "wnsm_verifier" in c]
    print(f"{tag}: real code: {len(mine_a)} worker line(s) in the warning; other heavy lines {len(ha) - len(mine_a)}")
    for c in mine_a:
        print("    WARNING ... Stop them before the open:", c.replace(os.environ.get("USERNAME", "\0"), "x"))
    print(f"{tag}: with the fix: {len(mine_b)} worker line(s); other heavy lines {len(hb) - len(mine_b)}")
    subprocess.run(["taskkill", "/PID", str(w.pid), "/T", "/F"], capture_output=True)

# the two test inputs of tests/test_live_path_15nov.py:190-210 against the fixed copy
out = "1234|py -3.13 -m apex.replay_batch tapes\n77|C:\\Python\\python.exe run_apex.py live\n\nnot a row\n4|\n"
ok = lambda cmd, **k: types.SimpleNamespace(returncode=0, stdout=out)
def none(cmd, **k):
    raise FileNotFoundError(cmd[0])
def only_wmic(cmd, **k):
    if cmd[0] == "powershell":
        raise FileNotFoundError("powershell")
    return types.SimpleNamespace(returncode=0, stdout="Node,CommandLine,ProcessId\nPC,pytest tests,901\n")
print("fixed copy, the test's three cases:", fixed.busy_python(own_pids={4}, run=ok) == [(1234, "py -3.13 -m apex.replay_batch tapes")],
      fixed.busy_python(run=none) is None, fixed.busy_python(run=only_wmic) == [(901, "pytest tests")])
other = "9|python -B -m research.audits.doc210.diagnose_handoff --deployed\n10|python -B -m research.audits.doc210.live_worker a 1 d 8780\n"
print("fixed copy, another research job is still listed:",
      fixed.busy_python(run=lambda cmd, **k: types.SimpleNamespace(returncode=0, stdout=other)))
