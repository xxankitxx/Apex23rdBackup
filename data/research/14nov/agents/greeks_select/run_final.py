"""finalists on JUDGED and WINDOW, once each (one pass over the sessions; same code path as arena.evaluate)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\greeks_select")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena, sweep
F = {"F1_gk_mom": arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\greeks_select\gen_gk_mom.py"),
     "F2_gk_mom_ng": arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\greeks_select\gen_gk_mom_ng.py")}
allR = []
for sp in ("window", "judged"):
    out = sweep.evaluate_many(F, split=sp, note=f"FINAL {sp} (once)",
                              save_trades=rf"D:\ApexOptions\data\research\14nov\agents\greeks_select\final_{sp}_trades.parquet")
    allR.append(sweep.show(out))
pd.concat(allR).to_csv(r"D:\ApexOptions\data\research\14nov\agents\greeks_select\final.csv", index=False)
