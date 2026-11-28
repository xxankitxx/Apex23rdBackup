"""Plateau check of the orb_late finalist on FOUND only (informational; the finalist itself is not changed)."""
import sys, time, functools
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import arena, openlib
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"


def orb_late(ctx, sets=((30, 225, 60), (60, 255, 60))):
    D = ctx["D"]
    if D["dte0"]:
        return []
    fs = D["fs"]; out = []
    for Nm, until, mmin in sets:
        br, hi, lo = openlib.orb_breaks(fs, Nm, until)
        for i, dirn in br:
            if i // 60 >= mmin:
                out.append((i, "PE" if dirn == 1 else "CE", f"orb{Nm}"))
    return out


V = {"orb_late_m45": functools.partial(orb_late, sets=((30, 225, 45), (60, 255, 60))),
     "orb_late_m75": functools.partial(orb_late, sets=((30, 225, 75), (60, 255, 75))),
     "orb_late_45_90": functools.partial(orb_late, sets=((45, 240, 60), (90, 285, 90)))}
for nm, g in V.items():
    t = time.time()
    R = arena.evaluate(g, name=nm, splits=("found",), day_types=("normal",), save=f"{OUT}/tr_found_{nm}.parquet")
    arena.record("opening", nm, R, "found only, plateau check of orb_late after the finalists were judged (not used to change it)")
    arena.report(R); print(f"[{nm}] {time.time() - t:.0f}s", flush=True)
    R.to_csv(f"{OUT}/res_found_{nm}.csv", index=False)
