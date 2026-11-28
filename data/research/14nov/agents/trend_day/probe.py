import sys, time
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena, numpy as np
for sp in ("found","judged","window"):
    d = arena.sessions(sp)
    ex = [x for x in d if arena.is_expiry(x)]
    print(sp, len(d), "expiry", len(ex), "expiry_wx", sum(arena.has_wx(x) for x in ex), "wx_all", sum(arena.has_wx(x) for x in d))
d = arena.sessions("found")
t=time.time(); c = arena.context(d[10]); print("ctx s", time.time()-t)
print(c["day"], c["meta"], c["D"]["dte"], c["D"]["iv"])
print(sorted(c["X"].keys()))
M = c["M"]
print(None if M is None else M.shape)
if M is not None:
    print(list(M.columns))
    print(M.iloc[60].to_string())
