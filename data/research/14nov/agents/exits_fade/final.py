"""run once: verify finalist 1 reproduces the grid on FOUND, then judge the finalists ONCE on judged and window."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena
step = sys.argv[1]
out = []
if step == "verify":
    R = arena.evaluate(os.path.join(HERE, "gen_fade3_rt60.py"), name="fade3_rt60", splits=("found",),
                       save=os.path.join(HERE, "final_found_rt60.parquet"))
    arena.record("exits_fade", "FINAL fade3_rt60 (found re-check)", R, note="generator re-check of grid cell all:rt60_sl25_h2700 + expiry all:e_base_h2700")
    arena.report(R); R.to_csv(os.path.join(HERE, "final_found_rt60.csv"), index=False)
else:
    name = step
    R = arena.evaluate(os.path.join(HERE, f"gen_{name}.py"), name=name, splits=("judged", "window"),
                       save=os.path.join(HERE, f"final_{name}.parquet"))
    arena.record("exits_fade", f"FINAL {name} (judged+window, once)", R, note="finalist judged once after tuning on found")
    arena.report(R); R.to_csv(os.path.join(HERE, f"final_{name}.csv"), index=False)
