"""Audit 213 / bridge. Link cannot start its worker: what does engine main see, and is the mapping given back?"""
import os, sys, time
from pathlib import Path
from unittest.mock import patch
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "data_init"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"))
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
from apex import config
from research.audits.doc210 import live_bridge as B
made = []
real = B.shared_memory.SharedMemory
def spy(*a, **k):
    m = real(*a, **k); made.append(m.name); return m
for label, exc in (("python.exe missing", FileNotFoundError(2, "No such file")), ("access denied", PermissionError(13, "denied")), ("out of memory", MemoryError())):
    with patch.object(B.shared_memory, "SharedMemory", side_effect=spy), patch.object(B.subprocess, "Popen", side_effect=exc):
        try:
            B.Link(config, print); out = "NO ERROR"
        except Exception as e:                       # engine main catches Exception and carries on
            out = f"engine main logs: SHADOW 24 unavailable, primary engine continues: {type(e).__name__}: {e}"
    try:
        real(name=made[-1], create=False, track=False).close(); left = "MAPPING LEFT OPEN"
    except FileNotFoundError:
        left = "mapping given back"
    print(f"  {label:20s} -> {out} | {left}")
# worker that dies at once (a broken import): what the engine sees at its first check
real_popen = B.subprocess.Popen
with patch.object(B.subprocess, "Popen", side_effect=lambda *a, **k: real_popen([sys.executable, "-c", "raise SystemExit(3)"])):
    said = []
    link = B.Link(config, said.append)
    time.sleep(1.5)
    from research.audits.doc210.test_live_session import observation
    link.after_step(observation(), True, time.perf_counter())
    print("  worker exits at once  -> paused", link.paused, said)
    link.close()
