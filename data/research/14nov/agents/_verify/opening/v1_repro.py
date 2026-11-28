"""Skeptic re-run of orb_late: arena.evaluate on found, judged, window (normal days; the generator returns [] on expiry days)."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\opening"
GEN = r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"
t = time.time()
R = arena.evaluate(GEN, name="orb_late", splits=("found", "judged", "window"), day_types=("normal",), save=os.path.join(V, "tr_repro.parquet"))
arena.report(R)
R.to_csv(os.path.join(V, "res_repro.csv"), index=False)
print(f"{time.time() - t:.0f}s", flush=True)
