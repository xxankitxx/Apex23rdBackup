import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import arena, pandas as pd
P = r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics"
R = arena.evaluate(os.path.join(P, "ivconf_f3.py"), name="F3 demand ZT.40 A.10 OR VP1.6", splits=("window",), day_types=("normal",), save=os.path.join(P, "final_window_ivconf_f3.parquet"))
arena.record("iv_dynamics", "F3 demand ZT.40 A.10 OR VP1.6 [WINDOW, final, with mfeat fallback]", R, "finalist 3, window evaluated once after tuning")
arena.report(R); R.to_csv(os.path.join(P, "final_window_f3.csv"), index=False)
