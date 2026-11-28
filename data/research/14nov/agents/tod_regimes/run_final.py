"""Finalists, scored ONCE on judged and window through arena.evaluate (found too for finalist 1, the official number)."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena
H = os.path.dirname(os.path.abspath(__file__))
# the measurement grid itself, logged for the multiple-testing count (14 triggers x 2 directions x 5 buckets x 2 day types)
C = pd.read_csv(os.path.join(H, "measure_cells.csv"))
arena.record("tod_regimes", "measure_grid_cells", C, f"{len(C)} cells of trigger x direction x bucket x day type, found only (measure.py)")
t0 = time.time()
R1 = arena.evaluate(os.path.join(H, "gen_tod_minimal.py"), name="tod_minimal", splits=("found", "judged", "window"), save=os.path.join(H, "final_tod_minimal.parquet"))
arena.record("tod_regimes", "FINAL_tod_minimal", R1, "finalist 1: S10 fade 09:45-13:00 + S60 follow 13:00-14:30; judged/window once")
arena.report(R1); print("secs", round(time.time() - t0), flush=True)
R2 = arena.evaluate(os.path.join(H, "gen_tod_union.py"), name="tod_union", splits=("judged", "window"), save=os.path.join(H, "final_tod_union.parquet"))
arena.record("tod_regimes", "FINAL_tod_union", R2, "finalist 2: union fade S10/ORB15/DAYX 09:45-13:00 + follow S60/S20H/DAYX 13:00-14:30; judged/window once")
arena.report(R2); print("secs", round(time.time() - t0))
pd.concat([R1, R2]).to_csv(os.path.join(H, "final_results.csv"), index=False)
