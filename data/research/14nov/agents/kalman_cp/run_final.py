"""finalists, judged once on the judged and window splits (after tuning on found was finished)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__))
import pandas as pd, arena
out = []
for f, nm in (("gen_cusum_flip.py", "F1_cusum_flip"), ("gen_drift_reversal.py", "F2_drift_reversal")):
    R = arena.evaluate(os.path.join(HERE, f), name=nm, splits=("judged", "window"), save=os.path.join(HERE, "trades", f"final__{nm}.parquet"))
    arena.record("kalman_cp", nm + "_FINAL", R, "final: judged + window, once")
    arena.report(R); out.append(R)
pd.concat(out).to_csv(os.path.join(HERE, "R_final.csv"), index=False)
print("done final")
