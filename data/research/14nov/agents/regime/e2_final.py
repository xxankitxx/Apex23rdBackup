"""E2: the three finalists, ONCE each, on the judged and window splits (tuning finished before this ran)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
H = os.path.dirname(os.path.abspath(__file__))
for g in sys.argv[1:]:
    R = arena.evaluate(os.path.join(H, g + ".py"), name=g, splits=("judged", "window"), save=os.path.join(H, f"trades_final_{g}.parquet"))
    arena.report(R)
    arena.record("regime", g + "_FINAL_judged_window", R, "finalist, judged + window once, after tuning on found")
    R.to_csv(os.path.join(H, f"res_final_{g}.csv"), index=False)
