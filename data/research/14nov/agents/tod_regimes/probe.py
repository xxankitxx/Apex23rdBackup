import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, numpy as np
t0 = time.time()
for sp in ("found", "judged", "window"):
    ds = arena.sessions(sp)
    ex = [d for d in ds if arena.is_expiry(d)]
    print(sp, len(ds), "expiry", len(ex), "expiry w/ wx", sum(arena.has_wx(d) for d in ex), "normal w/ wx", sum(arena.has_wx(d) for d in ds if not arena.is_expiry(d)))
print("t", time.time() - t0)
ds = arena.sessions("found")
for d in ds[:3]:
    t1 = time.time()
    c = arena.context(d)
    t2 = time.time()
    print(d, "ctx", round(t2 - t1, 2), "M", None if c["M"] is None else c["M"].shape, "dte", c["D"]["dte"], "meta", c["meta"])
    s = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")(c)
    T = arena.run_day(c, s)
    print("  run", round(time.time() - t2, 2), len(s), len(T))
c = arena.context(ds[0])
if c["M"] is not None:
    print(list(c["M"].columns))
print(list(c["X"].keys()))
