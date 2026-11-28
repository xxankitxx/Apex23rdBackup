import sys, os
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import pandas as pd, arena
H = os.path.dirname(os.path.abspath(__file__))
name = "F3_brk_tfreg_t300w"
R = arena.evaluate(os.path.join(H, "gen_brk_tfreg_t300w.py"), name=name, splits=("found", "judged", "window"), day_types=("normal",),
                   save=os.path.join(H, f"final_{name}.parquet"))
arena.record("exits_trend", name, R, note="final: evaluated once on found+judged+window, normal days; regime K=10 H=60 picked mid-plateau of 6 found looks")
arena.report(R)
R.to_csv(os.path.join(H, "final3.csv"), index=False)
