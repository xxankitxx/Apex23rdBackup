import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
path, name, note = sys.argv[1], sys.argv[2], sys.argv[3]
splits = tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("found",)
t = time.time()
R = arena.evaluate(path, name=name, splits=splits, day_types=("normal", "expiry"),
                   save=rf"D:\ApexOptions\data\research\14nov\agents\reentry\trades_{name}_{'_'.join(splits)}.parquet")
arena.record("reentry", name, R, note)
arena.report(R)
print("secs", round(time.time() - t))
