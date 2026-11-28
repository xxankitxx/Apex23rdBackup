import sys, time, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, lab1s
import numpy as np
for sp in ("found", "judged", "window"):
    days = arena.sessions(sp)
    nm = [d for d in days if d in lab1s.meta() and not arena.is_expiry(d)]
    ex = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)]
    nwx = [d for d in nm if arena.has_wx(d)]
    print(sp, len(days), "normal", len(nm), "normal_wx", len(nwx), "expiry_wx", len(ex))
days = arena.sessions("found")
t = time.time()
ctx = arena.context(days[10]); print("ctx load", time.time() - t, days[10])
D = ctx["D"]; X = ctx["X"]; M = ctx["M"]
print(D["fwd"][:5], np.nanmean(D["fwd"]), D["dte"], D["iv"], ctx["meta"])
print(None if M is None else (M.shape, list(M.columns)[:200]))
print(sorted(X.keys()))
t = time.time()
s = [(i, "CE", "x", dict(sl=0.08, tp=0.08, hold=600, floor=None, trail=999)) for i in range(600, 20000, 900)]
T = arena.run_day(ctx, s); print("run_day", time.time() - t, len(T))
import pandas as pd
print(pd.DataFrame(T)[["i_in","i_out","ret","why","peak","K","e","price"]])
