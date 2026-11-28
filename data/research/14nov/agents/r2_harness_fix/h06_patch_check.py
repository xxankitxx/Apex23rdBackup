"""r2_harness_fix h06: write arena_fix.patch (arena.py -> arena_fixed.py, unified diff) and smoke-test the fixed
harness on the window split WITHOUT touching the shared champion cache:
  1. legacy switches (ARENA_IV=interp, ARENA_BASIS=day, ARENA_FALLBACK=none) reproduce arena's own trades (h02 std);
  2. the fixed harness (zoh IV, 09:20 basis, model fallback, champion-priority pool, random null) runs end to end.

    py -3.13 h06_patch_check.py
"""
import os, sys, difflib, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd

SRC = r"D:\ApexOptions\data\research\14nov\work\arena.py"
NEW = os.path.join(HERE, "arena_fixed.py")
a = open(SRC, encoding="utf-8").read().splitlines(keepends=True)
b = open(NEW, encoding="utf-8").read().splitlines(keepends=True)
open(os.path.join(HERE, "arena_fix.patch"), "w", encoding="utf-8").writelines(
    difflib.unified_diff(a, b, fromfile="data/research/14nov/work/arena.py", tofile="data/research/14nov/work/arena.py (r2_harness_fix)"))
print("patch lines:", sum(1 for _ in open(os.path.join(HERE, "arena_fix.patch"), encoding="utf-8")))

import arena_fixed as AF
AF.CHAMP = os.path.join(HERE, "_champ_window_fixed.parquet")          # never the shared cache
G = r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py"
days = AF.sessions("window")
res = {}

# 1. legacy switches == arena
AF.IV_MODE, AF.BASIS, AF.FALLBACK = "interp", "day", "none"
AF._CTX.clear(); AF._PM.clear()
T0 = AF.trades(G, days)
H = pd.read_parquet(os.path.join(HERE, "h02_trades.parquet"))
H = H[(H.gen == "xfade") & (H["mode"] == "std") & H.day.isin(days)]
k = lambda X: sorted(zip(X.day, X.i_in.astype(int), X.i_out.astype(int), X.side, X.ret.round(6)))
res["legacy_equals_arena"] = dict(fixed_legacy=len(T0), arena=len(H), identical=k(T0) == k(H))
print(res)

# 2. the fixed harness end to end (champion on the window only, cached in this folder)
AF.IV_MODE, AF.BASIS, AF.FALLBACK = "zoh", "first5", "model"
AF._CTX.clear(); AF._PM.clear(); AF.DROPS.clear()
C = AF.trades(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py", days)
AF.champion_trades = lambda rebuild=False: C
R = AF.evaluate(G, name="xfade (fixed harness)", splits=("window",), nulls=6)
AF.report(R)
res["fixed_window"] = json.loads(R.to_json(orient="records"))
res["drops_fixed"] = pd.DataFrame(AF.DROPS).groupby("why").size().to_dict() if AF.DROPS else {}
json.dump(res, open(os.path.join(HERE, "h06.json"), "w"), indent=1, default=str)
