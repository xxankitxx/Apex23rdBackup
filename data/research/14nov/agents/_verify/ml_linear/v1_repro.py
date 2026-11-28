"""skeptic re-run of ml_A (frozen mirrored ridge, 4 blocks) through arena.evaluate on found, judged, window; both day types."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
GEN = r"D:\ApexOptions\data\research\14nov\agents\ml_linear\gen_A.py"
t0 = time.time()
R = arena.evaluate(GEN, name="ml_A_verify", splits=("found", "judged", "window"), save=os.path.join(V, "tr_repro.parquet"))
arena.report(R)
R.to_csv(os.path.join(V, "res_repro.csv"), index=False)
print(f"{time.time() - t0:.0f}s")
