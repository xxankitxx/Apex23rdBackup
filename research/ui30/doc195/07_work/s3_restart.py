"""Does the class lose the morning when the engine restarts? Compare the saved day file with the tape, and find the gaps."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import numpy as np, json
day = "2026-12-24"
z = np.load(f"D:/ApexOptions/research/books25dec/px/{day}.npz")
K = [str(x) for x in z["keys"]]; A = z["a"]; G = z["age"]
lv = json.load(open("D:/ApexOptions/data/learning/strike_levels.json"))["levels"]
s = slice(900, 900 + 390 * 60)
hhmm = lambda i: "%02d:%02d:%02d" % (9 + i // 3600, i % 3600 // 60, i % 60)
g = G[K.index("NIFTY|SPOT"), s]
bad = np.flatnonzero(~(g <= 5)) + 900
if len(bad):
    cut = np.flatnonzero(np.diff(bad) > 1)
    st = np.r_[bad[0], bad[cut + 1]]; en = np.r_[bad[cut], bad[-1]]
    print("stretches with no fresh index price:", [(hhmm(a), hhmm(b), int(b - a + 1)) for a, b in zip(st, en)][:12])
for i, k in enumerate(K):
    if k not in lv: continue
    l = A[i, s, 0]; l = np.where(G[i, s] <= 5, l, np.nan)
    print(f"{k[-8:]:9s} tape high {np.nanmax(l):8.2f} at {hhmm(900 + int(np.nanargmax(l)))} low {np.nanmin(l):8.2f} at {hhmm(900 + int(np.nanargmin(l)))} | saved file high {lv[k]['hi']:8.2f} low {lv[k]['lo']:8.2f} close {lv[k]['close']}")
