"""Last price of each strike near the money, one a second, for day195.mjs.  py -3.13 -B opt23.py DAY OUT"""
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import json, sys, numpy as np
day, out = sys.argv[1:3]
z = np.load(f"D:/ApexOptions/research/books25dec/px/{day}.npz", allow_pickle=True)
keys = [str(k) for k in z["keys"]]; a = z["a"]; age = z["age"]
print(a.shape, a.dtype, age.shape, len(keys), keys[:3], keys[-2:])
i0 = 15 * 60
spot = a[keys.index("NIFTY|SPOT"), i0:i0 + 22500, 0]
lo, hi = np.nanmin(spot), np.nanmax(spot)
res = {}
for n, k in enumerate(keys):
    p = k.split("|")
    if len(p) < 5 or p[2] != "2026-12-29": continue
    st = int(float(p[3]))
    if lo - 150 <= st <= hi + 150:
        x = a[n, i0:i0 + 22500, 0]; g = age[n, i0:i0 + 22500]
        res[f"{st}|{p[4]}"] = [[None if not np.isfinite(v) or v <= 0 else round(float(v), 2), None if not np.isfinite(w) else round(float(w), 1)] for v, w in zip(x, g)]
json.dump({"day": day, "from": 33300, "spot": [None if not np.isfinite(v) else round(float(v), 2) for v in spot], "marks": res}, open(out, "w"), separators=(",", ":"))
print(day, "spot", lo, hi, len(res), "contracts", sorted(res)[:30], os.path.getsize(out))
