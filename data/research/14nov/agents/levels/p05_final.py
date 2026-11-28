"""levels 05: the three finalists through arena.evaluate itself, judged and window ONCE each (finalist 1 also on found,
to confirm the generator file reproduces the scan). Every run recorded."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena
which = sys.argv[1]
splits = tuple(sys.argv[2].split(","))
assert "holdout" not in splits
t0 = time.time()
R = arena.evaluate(os.path.join(HERE, f"gen_{which}.py"), name=which, splits=splits,
                   save=os.path.join(HERE, "trades", f"final_{which}.parquet"))
arena.record("levels", f"FINAL_{which}", R, note="finalist; splits " + ",".join(splits))
R.to_csv(os.path.join(HERE, f"final_{which}.csv"), index=False)
arena.report(R)
print(f"{time.time() - t0:.0f} s")
