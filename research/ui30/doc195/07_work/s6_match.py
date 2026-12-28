"""The live engine writes only strikes within 150 points of the index (or held). Apply that to the archive run and match both ways."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import json, numpy as np
from collections import Counter
z = np.load("D:/ApexOptions/research/books25dec/px/2026-12-24.npz"); K = [str(x) for x in z["keys"]]
spot = z["a"][K.index("NIFTY|SPOT"), :, 0]
ev = json.load(open("s5_old_events.json"))
near = [e for e in ev if abs(float(e["key"].split("|")[3]) - spot[e["s"]]) <= 150]
live = [json.loads(x) for x in open("D:/ApexOptions/data/paper/strikes_2026-12-24.jsonl", encoding="utf-8")]
live = [e for e in live if e["key"] in K]
far_live = [e for e in live if abs(float(e["strike"]) - spot[int(e["t"]) - 1798083000]) > 150]
print("archive run, near the index:", len(near), "| live", len(live), "of which beyond 150 points (held by a book)", len(far_live))
def match(A, B):
    used, hit, miss = set(), 0, []
    for e in A:
        for j, x in enumerate(B):
            if j in used or x["key"] != e["key"] or x["label"] != e["label"] or x["dir"] != e["dir"]: continue
            if abs(x["t"] - e["t"]) <= 5 and abs(x["level"] - e["level"]) <= 0.006 * e["level"]:
                used.add(j); hit += 1; break
        else: miss.append(e)
    return hit, miss
h, m = match(live, ev); print("live events found in the archive run:", h, "of", len(live), "%.1f %%" % (100 * h / len(live)))
h2, m2 = match(near, live); print("archive events (near) found in the live file:", h2, "of", len(near), "%.1f %%" % (100 * h2 / len(near)))
print("not found again, live by label", Counter(e["label"] for e in m).most_common())
print("extra in the archive run by label", Counter(e["label"] for e in m2).most_common())
print("extra in the archive run by hour", Counter("%02d:%02d" % (9 + e["s"] // 3600, e["s"] % 3600 // 600 * 10) for e in m2).most_common(8))
