"""scalp p6: the two finalists through the UNPATCHED harness (arena.evaluate), found + judged + window, once."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, pandas as pd
for g in ("gen_scalp_accel", "gen_scalp_burst"):
    R = arena.evaluate(os.path.join(HERE, g + ".py"), name=g, splits=("found", "judged", "window"),
                       save=os.path.join(HERE, "trades_final", g + ".parquet"))
    arena.record("scalp", g + "|FINAL", R, "finalist, unpatched arena.evaluate, found + judged + window once")
    R.to_csv(os.path.join(HERE, f"R_{g}.csv"), index=False)
    arena.report(R)
    print(flush=True)
print("done")
