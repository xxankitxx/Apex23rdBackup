"""s09: can fastlab's 1-second quotes price a guest trade at an arbitrary second? Check against the engine's own
recorded entry / exit prices of lvl_trail_re (bid/ask at t_in and t_out) on the discovery sessions in fastlab."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab
import numpy as np

from apex import fastlab as FL

days = lab.fast_days()
print("fastlab discovery days:", days)
assert not (set(days) & set(lab.SEALED))
B = lab.books_by_day()
t0 = time.time()
err_in, err_out, miss = [], [], 0
for day in days:
    D = FL.load_day(day)
    K = list(D["K"]); opt = D["opt"]; t_open = D["t_open"]
    for t in B[day]["lvl_trail_re"]["trades"]:
        j = K.index(int(t["strike"])); s = 0 if t["rr"] == "CE" else 1
        i_in = int(round(t["t_in"] - t_open)); i_out = int(round(t["t_out"] - t_open))
        b_in, a_in = opt[i_in, j, s]; b_out, a_out = opt[i_out, j, s]
        if not np.isfinite(b_in) or not np.isfinite(b_out):
            miss += 1
            continue
        err_in.append(100 * (0.5 * (b_in + a_in) / t["entry"] - 1)); err_out.append(100 * (b_out / t["exit"] - 1))
    print(day, "loaded; shape", opt.shape, f"{time.time() - t0:.1f}s")
print("trades compared", len(err_in), "missing quote", miss)
print("fastlab mid at t_in vs the engine's entry price, %: median", round(float(np.median(err_in)), 2), "p10", round(float(np.percentile(err_in, 10)), 2),
      "p90", round(float(np.percentile(err_in, 90)), 2))
print("fastlab BID at t_out vs the engine's exit price, %: median", round(float(np.median(err_out)), 2), "p10", round(float(np.percentile(err_out, 10)), 2),
      "p90", round(float(np.percentile(err_out, 90)), 2))
