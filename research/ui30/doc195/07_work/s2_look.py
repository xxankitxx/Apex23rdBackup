"""Which contracts the archive holds on 23 and 24 December, and how often their last price refreshes."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import numpy as np, json
from collections import Counter
for day in ("2026-12-23", "2026-12-24"):
    z = np.load(f"D:/ApexOptions/research/books25dec/px/{day}.npz")
    k = [str(x) for x in z["keys"]]
    a, age, base = z["a"], z["age"], int(z["base"])
    print(day, len(k), "keys", a.shape, a.dtype, "base", base)
    s0, s1 = 900, 900 + 375 * 60 + 15 * 60
    for i, name in enumerate(k):
        ag = age[i, s0:s1]
        l = a[i, s0:s1, 0]
        fresh = np.nanmean(ag <= 5) if np.isfinite(ag).any() else float("nan")
        print(f"  {name:40s} seconds with a price {int(np.isfinite(l).sum()):6d}  fresh within 5 s {fresh:.3f}  last {l[np.isfinite(l)][-1] if np.isfinite(l).any() else None}  range {np.nanmin(l):.2f}-{np.nanmax(l):.2f}")
    c = Counter()
    for line in open(f"D:/ApexOptions/data/paper/strikes_{day}.jsonl", encoding="utf-8"):
        c[json.loads(line)["key"]] += 1
    inn = sum(v for q, v in c.items() if q in k)
    print("  recorded events", sum(c.values()), "contracts", len(c), "| in the archive's contracts", inn, "on", sum(q in k for q in c), "contracts")
