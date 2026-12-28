"""CPU share a BELOW_NORMAL process (the Shadow 24 worker's class) gets beside NORMAL and ABOVE_NORMAL ones, right now.
CPU seconds from time.process_time() over a 5 s wall window (process_time is coarse: 15.6 ms steps)."""
import os, subprocess, sys, time, json
if len(sys.argv) > 1:
    end = time.perf_counter() + 5.0; n = 0
    while time.perf_counter() < end:
        for i in range(20000): n += i
    print(json.dumps(round(time.process_time(), 3))); sys.exit(0)
import psutil
F = {"BELOW_NORMAL": subprocess.BELOW_NORMAL_PRIORITY_CLASS, "NORMAL": 0, "ABOVE_NORMAL": subprocess.ABOVE_NORMAL_PRIORITY_CLASS}
for rep in range(3):
    psutil.cpu_percent(None)
    ps = {k: subprocess.Popen([sys.executable, "-B", __file__, "x"], stdout=subprocess.PIPE, text=True, creationflags=v | subprocess.CREATE_NO_WINDOW) for k, v in F.items()}
    out = {k: json.loads(p.communicate(timeout=60)[0]) for k, p in ps.items()}
    print(f"rep {rep + 1}: machine {psutil.cpu_percent(None):.0f}% busy | CPU seconds in a 5 s window: " + ", ".join(f"{k} {v:.2f}" for k, v in out.items()))
