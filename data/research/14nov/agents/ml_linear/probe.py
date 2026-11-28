import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, numpy as np
for sp in ("found", "judged", "window"):
    days = arena.sessions(sp)
    ne = sum(arena.is_expiry(d) for d in days)
    nw = sum(arena.has_wx(d) for d in days)
    print(sp, len(days), "expiry", ne, "has_wx", nw)
days = arena.sessions("found")
t = time.time()
c = arena.context(days[10])
print("ctx time", time.time() - t, days[10], c["M"] is None)
if c["M"] is not None:
    M = c["M"]
    print(M.shape)
    print(list(M.columns))
    print(M.iloc[100].to_string())
print(c["meta"])
print(sorted(c["X"].keys()))
import os
cnt = 0
for d in days:
    p = os.path.join(arena.FE, f"{d}.parquet")
    if os.path.exists(p) or os.path.exists(os.path.join(arena.WX, f"{d}.parquet")):
        cnt += 1
print("found days with feat or wx", cnt, "of", len(days))
