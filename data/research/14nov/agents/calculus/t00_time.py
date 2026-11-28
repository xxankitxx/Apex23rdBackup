import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, numpy as np
days = arena.sessions("found")
print(len(days), days[:3], days[-3:])
C = arena.champion_trades()
print(C.columns.tolist()); print(C.groupby(C.day.isin(days)).size())
t = time.time()
for d in days[:4]:
    t1 = time.time(); ctx = arena.context(d); t2 = time.time()
    if ctx is None: print(d, None); continue
    D = ctx["D"]
    sig = [(3600, "CE", "x"), (7200, "PE", "x"), (12000, "CE", "x")]
    T = arena.run_day(ctx, sig); t3 = time.time()
    print(d, D["dte0"], D["dte"], arena.has_wx(d), ctx["M"] is None, round(t2-t1,2), round(t3-t2,2), [round(x["ret"],2) for x in T], ctx["meta"])
print(list(ctx["X"].keys()))
print(list(D.keys()))
