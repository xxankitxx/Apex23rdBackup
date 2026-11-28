"""the two finalists, ONCE each on found, judged and window, through arena.evaluate itself (after tuning ended)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena
H = r"D:\ApexOptions\data\research\14nov\agents\volnorm_mom"
pd.set_option("display.width", 260)
for nm, f, typ in (("FINAL_exp_zR900_1.5", "gen_exp_zr900.py", ("expiry",)), ("FINAL_norm_toward_open", "gen_norm_toward_open.py", ("normal",))):
    R = arena.evaluate(os.path.join(H, f), name=nm, splits=("found", "judged", "window"), day_types=typ,
                       save=os.path.join(H, f"trades_{nm}.parquet"))
    arena.record("volnorm_mom", nm, R, "finalist, arena.evaluate once on found+judged+window")
    arena.report(R); print(flush=True)
    R.to_csv(os.path.join(H, f"result_{nm}.csv"), index=False)
