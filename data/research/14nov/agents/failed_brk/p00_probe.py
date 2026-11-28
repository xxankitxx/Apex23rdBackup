import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
t0 = time.time()
for sp in ("found", "judged", "window"):
    d = arena.sessions(sp)
    ex = [x for x in d if arena.is_expiry(x)]
    print(sp, len(d), "expiry", len(ex), "expiry_wx", sum(arena.has_wx(x) for x in ex), "normal_wx", sum(arena.has_wx(x) for x in d if not arena.is_expiry(x)))
days = arena.sessions("found")
t1 = time.time()
ctx = arena.context(days[10]); print("ctx", time.time() - t1, ctx["day"], ctx["D"]["dte"], ctx["meta"])
D = ctx["D"]; print(np.nanmin(D["fs"]), np.nanmax(D["fs"]), D["fs"][59], D["iv"])
m = lab1s.meta()[days[10]]; print({k: (v if np.isscalar(v) else type(v)) for k, v in m.items()})
t1 = time.time()
tr = arena.run_day(ctx, [(3600, "CE", "x"), (9000, "PE", "y")]); print("run_day", time.time() - t1, tr)
C = arena.champion_trades(); print(C.columns.tolist(), len(C))
M = lab1s.meta(); od = sorted(M); print(od[0], od[-1], len(od))
print("total", time.time() - t0)
