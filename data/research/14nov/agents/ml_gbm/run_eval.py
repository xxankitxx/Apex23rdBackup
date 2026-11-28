"""ml_gbm: one arena.evaluate call, recorded.   py -3.13 run_eval.py GEN_FILE VARIANT SPLITS(comma) [DAYTYPES(comma)] [note]"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena

if __name__ == "__main__":
    gen, variant, splits = sys.argv[1], sys.argv[2], tuple(sys.argv[3].split(","))
    dts = tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("normal", "expiry")
    note = sys.argv[5] if len(sys.argv) > 5 else ""
    t0 = time.time()
    R = arena.evaluate(os.path.join(HERE, gen), name=variant, splits=splits, day_types=dts,
                       save=os.path.join(HERE, "trades", f"{variant}_{'_'.join(splits)}.parquet"))
    arena.record("ml_gbm", variant, R, note=note)
    arena.report(R)
    print(f"{time.time() - t0:.0f}s")
