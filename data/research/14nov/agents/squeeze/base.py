import sys, time, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, lab1s
import numpy as np, pandas as pd
C = arena.champion_trades()
for sp in ("found","judged","window"):
    days = arena.sessions(sp)
    for typ in ("normal","expiry"):
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        nwx = sum(arena.has_wx(d) for d in dd)
        print(sp, typ, len(dd), "wx", nwx, arena.stats(C[C.day.isin(dd)], dd))
t=time.time(); ctx = arena.context(arena.sessions("found")[10]); print("ctx s", time.time()-t)
print(ctx["M"].shape if ctx["M"] is not None else None)
print(list(ctx["M"].columns) if ctx["M"] is not None else None)
print(ctx["meta"])
