import sys, time, functools
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import arena, openlib
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
V = {"qxf_k60_r0.7": functools.partial(openlib.qxf, k0=60, rcap=0.7),
     "qxf_k60_r1.1": functools.partial(openlib.qxf, k0=60, rcap=1.1),
     "qxf_k75_r0.9": functools.partial(openlib.qxf, k0=75, rcap=0.9)}
for nm, g in V.items():
    t = time.time()
    R = arena.evaluate(g, name=nm, splits=("found",), day_types=("normal",), save=f"{OUT}/tr_found_{nm}.parquet")
    arena.record("opening", nm, R, "found only, normal days; plateau check")
    arena.report(R); print(f"[{nm}] {time.time() - t:.0f}s", flush=True)
    R.to_csv(f"{OUT}/res_found_{nm}.csv", index=False)
