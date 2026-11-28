"""skeptic re-run: arena.evaluate of gen_champ_fade60 on found, judged, window (both day types), trades saved."""
import os, sys, time
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import pandas as pd
import arena
HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_timing_vs_side\gen_champ_fade60.py"
t0 = time.time()
R = arena.evaluate(GEN, name="F2_champ_fade60", splits=("found", "judged", "window"), save=os.path.join(HERE, "idea_trades.parquet"))
R.to_csv(os.path.join(HERE, "v1_repro.csv"), index=False)
arena.report(R)
print("done", round(time.time() - t0), flush=True)
