"""supplementary null: each day keeps the idea's side but takes the entry SECOND of the idea on another day of the same
day type (a permutation, 5 seeds): tests whether the break timing adds anything beyond the time-of-day profile."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53]
I = pd.read_parquet(os.path.join(HERE, "v1_tr_idea.parquet"))
I["sig"] = I.i_in - 1
plan = {s: {} for s in SEEDS}
for s in SEEDS:
    rng = np.random.default_rng(s)
    for typ, g in I.groupby("typ"):
        perm = rng.permutation(g.sig.to_numpy())
        for d, side, t in zip(g.day, g.side, perm):
            plan[s][d] = (int(t), side)
out = {s: [] for s in SEEDS}
t0 = time.time()
for n_, d in enumerate(sorted(I.day.unique())):
    ctx = arena.context(d)
    if ctx is None:
        continue
    sp = I.loc[I.day == d, "split"].iloc[0]; typ = I.loc[I.day == d, "typ"].iloc[0]
    for s in SEEDS:
        t, side = plan[s][d]
        T = arena.run_day(ctx, [(t, side, "shuf")])
        for x in T:
            x["split"] = sp; x["typ"] = typ
        out[s] += T
    if n_ % 25 == 0:
        print(n_, d, f"{time.time() - t0:.0f}s", flush=True)
for s in SEEDS:
    pd.DataFrame(out[s]).to_parquet(os.path.join(HERE, f"v4_tr_shuf{s}.parquet"))
print("DONE", flush=True)
