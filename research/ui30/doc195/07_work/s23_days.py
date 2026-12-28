"""Per-day figures of the day-high half of the claim on its six days, and the size of effect the test could have seen."""
import glob, json, numpy as np
R = [json.loads(l) for p in sorted(glob.glob("s13_rows_*.jsonl")) for l in open(p)]
for side, nm in (("low", "A"), ("low", "B"), ("high", "A"), ("high", "B")):
    print(side, nm, {d + ("*" if any(r[1] for r in R if r[0] == d) else ""): (len(v), round(float(np.mean(v)), 1)) for d in ("2026-10-19", "2026-10-21", "2026-10-22", "2026-10-23", "2026-10-26", "2026-10-27") for v in [[r[10][3] for r in R if r[0] == d and r[2] == side and r[3] == nm and r[10][3] is not None]] if v})
