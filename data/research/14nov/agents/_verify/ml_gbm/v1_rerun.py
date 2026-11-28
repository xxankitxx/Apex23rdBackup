"""skeptic re-run of ml_gbm pxsym_short_q95 through arena.evaluate (read-only on shared files).
found = the walk-forward generator; judged / window = the frozen generator; both day types."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena

_orig = arena._minute_feats


def _ro_minute_feats(day):
    """read-only: never build (and write) a missing shared feature file; the px model does not read ctx['M']."""
    p = os.path.join(arena.FE, f"{day}.parquet")
    if not os.path.exists(p):
        return None
    M = pd.read_parquet(p)
    return M[[c for c in M.columns if not c.startswith("y_")]].reset_index(drop=True)


arena._minute_feats = _ro_minute_feats
G = r"D:\ApexOptions\data\research\14nov\agents\ml_gbm"

if __name__ == "__main__":
    t0 = time.time()
    R1 = arena.evaluate(os.path.join(G, "gen_pxsym_short_q95_wf.py"), name="wf", splits=("found",), day_types=("normal", "expiry"),
                        save=os.path.join(HERE, "rerun_wf_found.parquet"))
    arena.report(R1); print(f"{time.time() - t0:.0f}s", flush=True)
    R2 = arena.evaluate(os.path.join(G, "gen_pxsym_short_q95.py"), name="frozen", splits=("judged", "window"), day_types=("normal", "expiry"),
                        save=os.path.join(HERE, "rerun_frozen_jw.parquet"))
    arena.report(R2); print(f"{time.time() - t0:.0f}s", flush=True)
    pd.concat([R1, R2]).to_csv(os.path.join(HERE, "rerun.csv"), index=False)
