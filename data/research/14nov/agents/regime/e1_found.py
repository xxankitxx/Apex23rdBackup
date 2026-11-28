"""E1: the three generators through arena.evaluate on the FOUND split (the lab's check)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
H = os.path.dirname(os.path.abspath(__file__))
for g in sys.argv[1:]:
    R = arena.evaluate(os.path.join(H, g + ".py"), name=g, splits=("found",), save=os.path.join(H, f"trades_found_{g}.parquet"))
    arena.report(R)
    arena.record("regime", g + "_ARENA_found", R, "arena.evaluate found split (verifies the lab)")
    R.to_csv(os.path.join(H, f"res_found_{g}.csv"), index=False)
