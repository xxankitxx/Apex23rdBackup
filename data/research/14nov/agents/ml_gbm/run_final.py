"""ml_gbm finalist through arena: walk-forward generator on the found half (out of sample, and a check that the
label-table sim equals arena), then the FROZEN generator once on judged and window (normal days: the model is a
normal-day model and offers nothing on expiry days).        py -3.13 run_final.py NAME"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena

if __name__ == "__main__":
    name = sys.argv[1]
    t0 = time.time()
    os.makedirs(os.path.join(HERE, "trades"), exist_ok=True)
    R1 = arena.evaluate(os.path.join(HERE, f"gen_{name}_wf.py"), name=f"{name}_wf", splits=("found",), day_types=("normal",),
                        save=os.path.join(HERE, "trades", f"{name}_wf_found.parquet"))
    arena.record("ml_gbm", f"{name}_wf found", R1, note="walk-forward models on found (Jul-Oct test months; May-Jun no trades)")
    arena.report(R1); print(f"{time.time() - t0:.0f}s", flush=True)
    R2 = arena.evaluate(os.path.join(HERE, f"gen_{name}.py"), name=name, splits=("judged", "window"), day_types=("normal",),
                        save=os.path.join(HERE, "trades", f"{name}_judged_window.parquet"))
    arena.record("ml_gbm", f"{name} frozen judged+window", R2, note="frozen on all found normal sessions; evaluated once")
    arena.report(R2); print(f"{time.time() - t0:.0f}s", flush=True)
    pd.concat([R1, R2]).to_csv(os.path.join(HERE, f"arena_{name}.csv"), index=False)
