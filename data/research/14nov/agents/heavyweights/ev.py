"""heavyweights / ev: one arena.evaluate call, recorded.
    py -3.13 ev.py <generator.py> <variant name> <splits comma list> [note]
Saves the trades to ev_<variant>_<splits>.parquet and the rows to ev_<variant>_<splits>.csv."""
import os, sys, time
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
if __name__ == "__main__":
    gen, name, sp = sys.argv[1], sys.argv[2], tuple(sys.argv[3].split(","))
    note = sys.argv[4] if len(sys.argv) > 4 else ""
    t0 = time.time()
    tag = f"{name}_{'-'.join(sp)}"
    R = arena.evaluate(os.path.join(HERE, gen), name=name, splits=sp, save=os.path.join(HERE, f"ev_{tag}.parquet"))
    arena.record("heavyweights", name, R, note=note or f"arena.evaluate {sp}")
    arena.report(R)
    R.to_csv(os.path.join(HERE, f"ev_{tag}.csv"), index=False)
    print("seconds", round(time.time() - t0))
