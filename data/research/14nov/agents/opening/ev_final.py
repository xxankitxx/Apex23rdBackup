"""The three finalists, judged and window splits, ONCE each (tuning finished on found)."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
for nm in sys.argv[1:]:
    t = time.time()
    R = arena.evaluate(f"{OUT}/gen_{nm}.py", name=nm, splits=("judged", "window"), day_types=("normal",), save=f"{OUT}/tr_final_{nm}.parquet")
    arena.record("opening", f"FINAL_{nm}", R, "finalist: judged + window, evaluated once")
    arena.report(R); print(f"[{nm}] {time.time() - t:.0f}s", flush=True)
    R.to_csv(f"{OUT}/res_final_{nm}.csv", index=False)
