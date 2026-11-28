import os, sys, pickle
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\r2_signal_handover"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
sys.path.insert(0, OUT)
from analyze_f1 import dd_of, frame, st, STORE, SEEDS
N2 = pickle.load(open(os.path.join(OUT, "null2.pkl"), "rb"))
for sp in ("found", "judged", "window"):
    for typ in ("normal", "expiry"):
        days = dd_of(sp, typ)
        per = []; dsum = []
        for sd in SEEDS:
            rets = [x for d in days if d in N2 for x in N2[d]["null"][sd]]
            dd = [100 * (np.prod(1 + np.array(N2[d]["null"][sd]) / 100) - 1) if d in N2 else 0.0 for d in days]
            per.append(np.mean(rets)); dsum.append(np.sum(dd))
        print(f"{sp:6s} {typ:6s} indep-null per_trade mean {np.mean(per):.2f} (sd {np.std(per, ddof=1):.2f}) day_sum mean {np.mean(dsum):.1f} (sd {np.std(dsum, ddof=1):.1f})  seeds {[round(x,1) for x in dsum]}")
# both day types together
for sp in ("found", "judged", "window"):
    days = dd_of(sp, "normal") + dd_of(sp, "expiry")
    print(sp, "ALL days idea", st(frame("idea", days), days), "pool", st(frame("pool", days), days), "d30", st(frame("d30", days), days))
