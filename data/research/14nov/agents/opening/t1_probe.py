import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
t = time.time()
import arena, lab1s
lab1s.meta(); print("meta", round(time.time() - t, 2))
ds = arena.sessions("found")
for d in ds[11:15]:
    t = time.time(); ctx = arena.context(d); a = time.time() - t
    t = time.time(); tr = arena.run_day(ctx, [(1000, "CE", "x")]); b = time.time() - t
    print(d, round(a, 2), round(b, 2), ctx["M"] is None)
import cProfile, pstats
cProfile.run("arena.context(ds[20])", r"D:\ApexOptions\data\research\14nov\agents\opening\prof.out")
pstats.Stats(r"D:\ApexOptions\data\research\14nov\agents\opening\prof.out").sort_stats("cumulative").print_stats(12)
