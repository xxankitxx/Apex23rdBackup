"""s06: what the fastlab day cache holds (discovery sessions only, read-only: the .npz is opened directly, never rebuilt)."""
import os
import sys
import numpy as np
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

CACHE = r"D:\ApexOptions\data\research\fastlab"
for day in lab.DISCOVERY[:2]:
    assert day in lab.DISCOVERY and day not in lab.SEALED
    p = os.path.join(CACHE, day + ".npz")
    print(day, os.path.exists(p))
    if not os.path.exists(p):
        continue
    with np.load(p, allow_pickle=False) as z:
        for k in z.files:
            a = z[k]
            print("  ", k, a.dtype, a.shape, (float(np.nanmin(a)), float(np.nanmax(a))) if a.dtype.kind == "f" and a.size else (a if a.size < 3 else ""))
print([d for d in lab.DISCOVERY if os.path.exists(os.path.join(CACHE, d + ".npz"))])
