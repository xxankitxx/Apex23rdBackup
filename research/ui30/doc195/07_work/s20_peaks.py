"""How many level records the engine wrote in one step: each is a separate open + write + close on the trading thread."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json
from collections import Counter
mx = []; allc = Counter(); early = 0; tot = 0; gt10 = 0; gt10e = 0
for p in sorted(glob.glob("D:/ApexOptions/data/paper/strikes_20??-??-??.jsonl")):
    c = Counter(); w = {}
    for l in open(p, encoding="utf-8"):
        t = l[6:l.index(",")]; c[t] += 1; w[t] = l.split('"time": "')[1][:8]
    t, n = c.most_common(1)[0]; mx.append((n, os.path.basename(p)[8:18], w[t]))
    for t, n in c.items():
        tot += 1
        if n >= 10: gt10 += 1; gt10e += w[t] < "09:16:00"
mx.sort(reverse=True)
print("largest number of records in one step, per day: top", mx[:6], "| middle day", mx[len(mx) // 2], "| smallest", mx[-1])
print("steps with a record", tot, "| steps with 10 or more", gt10, "of them before 09:16", gt10e)
