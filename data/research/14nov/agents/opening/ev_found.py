"""Evaluate opening-theme variants on the FOUND split only (arena.evaluate, pooled with the champion), record each."""
import sys, time, json, functools
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import pandas as pd
import arena, openlib

OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"


def orb_late(ctx):
    D = ctx["D"]
    if D["dte0"]:
        return []
    fs = D["fs"]; out = []
    for Nm, until, mmin in ((30, 225, 60), (60, 255, 60)):
        br, hi, lo = openlib.orb_breaks(fs, Nm, until)
        for i, dirn in br:
            if i // 60 >= mmin:
                out.append((i, "PE" if dirn == 1 else "CE", f"orb{Nm}"))
    return out


V = {
    "qxf_k60_r0.9": functools.partial(openlib.qxf, k0=60, rcap=0.9),
    "qxf_k60_r0.9_n3": functools.partial(openlib.qxf, k0=60, rcap=0.9, nth_max=3),
    "qxf_k60_dm0.4": functools.partial(openlib.qxf, k0=60, rcap=99, dm_max=0.4),
    "qxf_k60_r0.9_h45": functools.partial(openlib.qxf, k0=60, rcap=0.9, exits=dict(hold=2700)),
    "orb_late_30_60": orb_late,
}
names = sys.argv[1:] or list(V)
for nm in names:
    t = time.time()
    R = arena.evaluate(V[nm], name=nm, splits=("found",), day_types=("normal",), save=f"{OUT}/tr_found_{nm}.parquet")
    arena.record("opening", nm, R, "found only, normal days")
    arena.report(R); print(f"[{nm}] {time.time() - t:.0f}s", flush=True)
    R.to_csv(f"{OUT}/res_found_{nm}.csv", index=False)
