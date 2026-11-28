"""score the time-shuffle null and an early-window uniform null summary, plus a day-level paired comparison."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
HERE = os.path.dirname(os.path.abspath(__file__))


def daylist(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


rows = []
I = pd.read_parquet(os.path.join(HERE, "v1_tr_idea.parquet"))
for s in [11, 23, 37, 41, 53]:
    T = pd.read_parquet(os.path.join(HERE, f"v4_tr_shuf{s}.parquet"))
    for sp in ("found", "judged", "window"):
        for typ in ("normal", "expiry"):
            dd = daylist(sp, typ)
            rows.append(dict(seed=s, split=sp, days=typ, **arena.stats(T[T.day.isin(dd)], dd)))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "v5_shuf_res.csv"), index=False)
print(R[["seed", "split", "days", "trades", "per_trade", "day_sum", "t"]].to_string(index=False))
g = R.groupby(["split", "days"]).agg(per_trade=("per_trade", "mean"), pt_sd=("per_trade", "std"), day_sum=("day_sum", "mean"), ds_sd=("day_sum", "std"),
                                      ds_max=("day_sum", "max"))
print("\nSHUFFLE NULL mean"); print(g.round(2).to_string())
# bootstrap of the idea's normal-day per-trade mean (day resampling) for a CI
rng = np.random.default_rng(7)
for sp in ("found", "judged"):
    for typ in ("normal", "expiry"):
        x = I[(I.split == sp) & (I.typ == typ)].ret.to_numpy()
        bs = [rng.choice(x, len(x)).mean() for _ in range(4000)]
        print(sp, typ, "idea per_trade", round(x.mean(), 2), "boot 90% CI", np.round(np.percentile(bs, [5, 95]), 2), "median trade", round(np.median(x), 2))
