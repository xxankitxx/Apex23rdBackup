"""The levels each trade carries (sr_in, sr_breaks): the same price under several names, "OR" entries on trades bought before 09:30,
and how often the 12-break limit was hit. Read from the ORIGINAL day files, one day at a time (195A is not used).
A purchase shared by several books counts once (contract, second, price)."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json, re, sys
from collections import Counter
C, cap, cap1 = Counter(), Counter(), Counter()
fs = sorted(glob.glob("D:/ApexOptions/data/paper/20??-??-??.json")); a, b = int(sys.argv[1]), int(sys.argv[2])
for p in fs[a:b]:
    seen = set()
    for name, bk in json.load(open(p, encoding="utf-8")).items():
        for t in (bk.get("trades") or []) if isinstance(bk, dict) else []:
            C["rows"] += 1; v = t.get("sr_in")
            if not v: continue
            C["rows with levels"] += 1; cap[len(t.get("sr_breaks") or [])] += 1
            k = (t.get("key"), t.get("t_in") or t.get("time_in") or t.get("in"), t.get("entry"))
            if k in seen: continue
            seen.add(k); C["purchases"] += 1; cap1[len(t.get("sr_breaks") or [])] += 1
            dup = any(len({x[0] for x in v[s]}) < len(v[s]) for s in ("res", "sup")); C["one price listed twice or more"] += dup
            early = str(t.get("time_in") or "")[:5] < "09:30" and bool(t.get("time_in")); C["bought before 09:30"] += early
            C["  of those, a level called OR"] += early and any(x[1].startswith("OR") for s in ("res", "sup") for x in v[s])
            r = v["res"][0][0] if v["res"] else None; C["nearest resistance has two or more names"] += r is not None and sum(x[0] == r for x in v["res"]) > 1
json.dump([C, cap, cap1], open(f"s8_part_{a:02d}.json", "w")); print(a, b, dict(C))
