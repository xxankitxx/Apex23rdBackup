"""the official path: arena.evaluate on found / judged / window, both day types, pooled with the cached champion."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import arena
HERE = os.path.dirname(os.path.abspath(__file__))
R = arena.evaluate(os.path.join(HERE, "gen_orbfade.py"), name="orbfade", save=os.path.join(HERE, "v3_eval_trades.parquet"))
R.to_csv(os.path.join(HERE, "v3_eval.csv"), index=False)
arena.report(R)
