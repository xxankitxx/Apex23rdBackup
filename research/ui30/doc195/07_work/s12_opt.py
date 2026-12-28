import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import numpy as np, datetime as dt
for d in ("2026-10-19", "2026-12-24"):
    z = np.load(f"D:/ApexOptions/research/itm5dec/out/opt_{d}.npz"); K = z["K"]; L = z["ltp"]; t0 = float(z["t_open"])
    print(d, "expiry", z["expiry"], "open", dt.datetime.fromtimestamp(t0), "strikes", K[0], K[-1], L.shape)
    x = np.load(f"D:/ApexOptions/research/books25dec/px/{d}.npz"); ks = [str(k) for k in x["keys"]]; sp = x["a"][ks.index("NIFTY|SPOT"), 900:900 + 22501, 0]
    j = int(np.argmin(abs(K - np.nanmedian(sp))))
    print("  nan share near the money", np.isnan(L[:, j]).mean(0), "seconds with an unchanged price", (np.diff(L[:, j], axis=0) == 0).mean(0))
    k = f"NIFTY|OPT|{str(z['expiry'])}|{K[j]}|CE"
    if k in ks:
        a = x["a"][ks.index(k), 900:900 + 22501, 0]; same = np.nanmean(np.abs(a - L[:, j, 0]) < .006); print("  same as the other archive on", k, "%.4f of seconds" % same)
