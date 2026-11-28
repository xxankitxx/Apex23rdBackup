"""arena.evaluate wrapper: py -3.13 run_arena.py <gen.py> <variant name> <splits comma> <day_types comma> [note]"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
gen, name, sp, dt_ = sys.argv[1], sys.argv[2], tuple(sys.argv[3].split(",")), tuple(sys.argv[4].split(","))
note = sys.argv[5] if len(sys.argv) > 5 else ""
t0 = time.time()
tag = name.replace(" ", "_")
R = arena.evaluate(os.path.join(HERE, gen), name=name, splits=sp, day_types=dt_, save=os.path.join(HERE, "res", f"{tag}_{'_'.join(sp)}.parquet"))
arena.record("oi_flow", name, R, note)
arena.report(R)
R.to_csv(os.path.join(HERE, "res", f"{tag}_{'_'.join(sp)}.csv"), index=False)
print("seconds", round(time.time() - t0, 1))
