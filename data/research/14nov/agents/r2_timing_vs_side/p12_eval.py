"""arena scoring of the finalists (multi_eval mirrors arena.evaluate; one context load per session), recorded with
arena.record. usage: p12_eval.py <split,split> <tag>"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work")
import warnings; warnings.filterwarnings("ignore")
import pandas as pd
import arena, multi_eval
splits = tuple(sys.argv[1].split(",")); tag = sys.argv[2]
assert "holdout" not in splits
G = {"F1_er25_ivatm": os.path.join(HERE, "gen_tvs_er25_ivatm.py"), "F2_champ_fade60": os.path.join(HERE, "gen_champ_fade60.py"),
     "F3_er25_fade20_normal": os.path.join(HERE, "gen_tvs_er25_fade20_normal.py")}
if "found" in splits:
    G["champion_replica"] = r"D:\ApexOptions\data\research\14nov\work\gen_champion.py"
t0 = time.time()
R = multi_eval.multi_evaluate(G, splits=splits, save_dir=os.path.join(HERE, f"trades_{tag}"), log=lambda s: print(s, round(time.time() - t0), flush=True))
allR = []
for k, r in R.items():
    if k != "champion_replica":
        arena.record("r2_timing_vs_side", f"{k}@{tag}", r, note=f"multi_eval {splits}")
    allR.append(r)
X = pd.concat(allR, ignore_index=True)
X.to_csv(os.path.join(HERE, f"eval_{tag}.csv"), index=False)
arena.report(X)
print("done", round(time.time() - t0))
