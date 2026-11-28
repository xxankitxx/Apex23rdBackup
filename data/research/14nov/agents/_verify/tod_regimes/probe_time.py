import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
g = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\tod_regimes\gen_tod_minimal.py")
days = arena.sessions("found")[:3]
for d in days:
    t0 = time.time(); ctx = arena.context(d); t1 = time.time()
    s = g(ctx); t2 = time.time()
    T = arena.run_day(ctx, s); t3 = time.time()
    print(d, arena.is_expiry(d), arena.has_wx(d), "ctx %.2f gen %.2f run %.2f" % (t1-t0, t2-t1, t3-t2), len(s), len(T))
    print(s[:6])
