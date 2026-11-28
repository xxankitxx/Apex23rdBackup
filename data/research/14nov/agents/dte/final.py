"""the ONE look at judged and window for the three finalists (tuning finished on found)."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena
A = r"D:\ApexOptions\data\research\14nov\agents\dte"
t = time.time()
R1 = arena.evaluate(A + r"\gen_dte_switch.py", name="dte_switch", splits=("found", "judged", "window"), save=A + r"\trades\F1_dte_switch_all.parquet")
arena.record("dte", "FINAL_dte_switch", R1, "finalist 1: found replication via arena.evaluate + the one judged/window look")
arena.report(R1); print("secs", round(time.time() - t), flush=True)
R2 = arena.evaluate(A + r"\gen_dte_switch_multi.py", name="dte_switch_multi", splits=("judged", "window"), save=A + r"\trades\F2_dte_switch_multi_jw.parquet")
arena.record("dte", "FINAL_dte_switch_multi", R2, "finalist 2: the one judged/window look")
arena.report(R2); print("secs", round(time.time() - t), flush=True)
R3 = arena.evaluate(A + r"\gen_dte_switch_z35.py", name="dte_switch_z35", splits=("judged", "window"), save=A + r"\trades\F3_dte_switch_z35_jw.parquet")
arena.record("dte", "FINAL_dte_switch_z35", R3, "finalist 3: the one judged/window look")
arena.report(R3); print("secs", round(time.time() - t), flush=True)
pd.concat([R1, R2, R3]).to_csv(A + r"\final_results.csv", index=False)
