import sys, time, cProfile, pstats; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\expiry')
import xlab, arena
ctx = arena.context("2026-09-22")
def go():
    for i in range(1000, 19000, 60):
        for s in ("CE","PE"):
            arena.run_day(ctx, [(i, s, "t", {})])
cProfile.run("go()", r"D:\ApexOptions\data\research\14nov\agents\expiry\prof.out")
p = pstats.Stats(r"D:\ApexOptions\data\research\14nov\agents\expiry\prof.out"); p.sort_stats("cumulative").print_stats(18)
