"""two more fair nulls for gen_fb_or15slow (every base trade replaced by one random trade, run alone through run_day):
  tod   random second drawn from the idea's OWN pooled entry-second distribution (all its found + judged + window
        entries, +-300 s jitter), side drawn with the idea's CE share -> same time-of-day profile, no side knowledge
  post  random second uniform in (signal, signal + 1800] with the trade's own side -> the side is known by then
        (causal), only the exact failure second is randomised
Writes T_null_tod_<seed>.parquet / T_null_post_<seed>.parquet here."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena
import verify as V

arena._price = V._price
B = pd.read_parquet(os.path.join(HERE, "T_base.parquet"))
POOL = (B.i_in.to_numpy() - 1).astype(int)
PCE = float((B[B.split.isin(["found", "judged"])].side == "CE").mean())
out = {f"null_{m}_{s}": [] for m in ("tod", "post") for s in V.SEEDS}
log = open(os.path.join(HERE, "null2.log"), "w", encoding="utf-8")
t0 = time.time()
for sp in V.SPL:
    for d in V.exp_days(sp):
        bd = B[B.day == d]
        if not len(bd):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        V._PC.clear()
        for mode in ("tod", "post"):
            for seed in V.SEEDS:
                rng = np.random.default_rng([seed, int(d.replace("-", "")), 4 if mode == "tod" else 5])
                for t in bd.itertuples():
                    si = int(t.i_in) - 1
                    if mode == "tod":
                        r = int(np.clip(POOL[rng.integers(len(POOL))] + rng.integers(-300, 301), V.LO, V.HI))
                        side = "CE" if rng.random() < PCE else "PE"
                    else:
                        r = int(rng.integers(si + 1, min(V.HI, si + 1800) + 1))
                        side = t.side
                    tr = arena.run_day(ctx, [(r, side, "null")])
                    for x in tr:
                        x["split"] = sp; x["seed"] = seed
                    out[f"null_{mode}_{seed}"] += tr
        print(f"{sp} {d} {time.time() - t0:.0f}s", file=log, flush=True)
for k, v in out.items():
    pd.DataFrame(v).to_parquet(os.path.join(HERE, f"T_{k}.parquet"))
print(f"DONE {time.time() - t0:.0f}s", file=log, flush=True)
