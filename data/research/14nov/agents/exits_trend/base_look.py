import sys, time
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena, lab1s, os
import pandas as pd
C = arena.champion_trades()
print(C.columns.tolist(), len(C))
for sp in ("found","judged","window"):
    days = arena.sessions(sp)
    for typ in ("normal","expiry"):
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        print(sp, typ, len(dd), sum(arena.has_wx(d) for d in dd), arena.stats(C[C.day.isin(dd)], dd))
f = C[C.day.isin(arena.sessions("found"))]
print(f.groupby("why").ret.agg(["count","mean"]))
print(f.groupby(f.dte==0).hold_s.describe())
print(f.groupby("price").ret.agg(["count","mean"]))
