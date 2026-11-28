import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
g = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx30.py")
days = [d for d in arena.sessions("found") if not arena.is_expiry(d)][:3]
for d in days:
    t = time.time(); ctx = arena.context(d); t1 = time.time()
    s = g(ctx); t2 = time.time()
    T = arena.run_day(ctx, s); t3 = time.time()
    print(d, arena.has_wx(d), len(s), [(x["i_in"], x["side"], round(x["ret"], 1), x["why"], x["price"]) for x in T], "ctx %.1f gen %.1f run %.1f" % (t1 - t, t2 - t1, t3 - t2))
print(len(arena.sessions("found")), len(arena.sessions("judged")), len(arena.sessions("window")))
