"""On how many of the 40 recorded days did the engine restart inside the session? (each restart empties the levels)"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json, os
R = "D:/ApexOptions/data/paper/"
days = [os.path.basename(p)[8:18] for p in sorted(glob.glob(R + "strikes_20??-??-??.jsonl"))]
out = {}
for d in days:
    rs = []
    p = R + f"events_{d}.jsonl"
    if not os.path.exists(p):
        out[d] = None; continue
    for line in open(p, encoding="utf-8", errors="replace"):
        if "restart" not in line: continue
        try: e = json.loads(line)
        except ValueError: continue
        if e.get("k") == "SYSTEM" and "restart" in str(e.get("x")):
            if "09:15:00" <= e["t"] <= "15:40:00": rs.append((e["t"], str(e["x"])[:70]))
    out[d] = rs
n = sum(1 for v in out.values() if v)
print("days", len(days), "| days with a restart inside the session", n, "| restarts", sum(len(v or []) for v in out.values()), "| no events file", [d for d, v in out.items() if v is None])
for d, v in out.items():
    if v: print(d, len(v), [x[0] for x in v][:8], v[0][1])
json.dump(out, open("s4_restarts.json", "w"))
