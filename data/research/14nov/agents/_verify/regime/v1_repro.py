"""skeptic re-run: arena.evaluate on found, judged, window, both day types, for the claimed F1 HMM calm-fade generator."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena
HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\regime\gen_hmm_fadecalm.py"
t0 = time.time()
R = arena.evaluate(GEN, name="F1_hmm_fadecalm_rerun", splits=("found", "judged", "window"), save=os.path.join(HERE, "tr_repro.parquet"))
arena.report(R)
R.to_csv(os.path.join(HERE, "res_repro.csv"), index=False)
print("elapsed", round(time.time() - t0, 1), "s")
