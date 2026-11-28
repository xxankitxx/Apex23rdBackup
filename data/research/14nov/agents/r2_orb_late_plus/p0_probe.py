import sys, time, os
t0 = time.time()
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, lab1s
print("import", round(time.time() - t0, 1))
M = lab1s.meta(); print("meta", round(time.time() - t0, 1))
for sp in ("found", "judged", "window"):
    d = arena.sessions(sp)
    ex = [x for x in d if arena.is_expiry(x)]
    nw = [x for x in d if not arena.is_expiry(x)]
    print(sp, len(d), "normal", len(nw), "wx", sum(arena.has_wx(x) for x in nw), "expiry", len(ex), "wx", sum(arena.has_wx(x) for x in ex))
print(open(arena.CHAMP + ".sig").read(), os.path.getmtime(arena.CHAMP))
import pandas as pd
C = arena.champion_trades(); print(len(C), C.columns.tolist()); print(C.price.value_counts())
t1 = time.time(); ctx = arena.context(arena.sessions("found")[3]); print("ctx", round(time.time() - t1, 1), ctx["meta"], ctx["M"] is None)
