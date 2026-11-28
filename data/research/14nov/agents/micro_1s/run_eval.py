import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import arena, pandas as pd
name = sys.argv[1]; splits = tuple(sys.argv[2].split(","))
R = arena.evaluate(os.path.join(HERE, name + ".py"), name=name, splits=splits, save=os.path.join(HERE, f"trades_{name}_{'_'.join(splits)}.parquet"))
arena.report(R)
arena.record("micro_1s", name + "@" + "+".join(splits), R, sys.argv[3] if len(sys.argv) > 3 else "")
R.to_csv(os.path.join(HERE, f"R_{name}_{'_'.join(splits)}.csv"), index=False)
