import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import numpy as np, glob
def show(p):
    z = np.load(p, allow_pickle=False)
    print("==", p)
    for k in z.files:
        try:
            a = z[k]; print("  ", k, a.shape, a.dtype, a.ravel()[:3] if a.size else "")
        except Exception as e: print("  ", k, "unreadable", type(e).__name__)
show("D:/ApexOptions/data/research/fastlab/2026-11-23.npz")
show("D:/ApexOptions/research/itm5dec/out/opt_2026-11-25.npz")
show("D:/ApexOptions/research/books25dec/agents/09_work/p_2026-05.npz")
