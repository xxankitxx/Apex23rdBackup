import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
here = "D:/ApexOptions/data/research/14nov/agents/gap"
for g in sys.argv[1:]:
    R = arena.evaluate(os.path.join(here, g + ".py"), name=g, splits=("found",), save=os.path.join(here, f"trades_{g}_found.parquet"))
    arena.record("gap", g, R, "arena found")
    arena.report(R)
    R.to_csv(os.path.join(here, f"R_{g}_found.csv"), index=False)
