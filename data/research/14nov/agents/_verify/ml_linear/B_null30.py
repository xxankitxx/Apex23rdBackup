"""a wider timing null for ml_B: 30 more seeds of nullT (same days, same count and side multiset as the idea's executed
trades, uniform random decision seconds 2759..8099), to turn "beats 5 seeds" into an empirical rank. Read-only."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
LO, HI = 45 * 60 + 59, 134 * 60 + 59
TRIES = 150
SEEDS = [101 + 17 * k for k in range(30)]
_orig_mf = arena._minute_feats
arena._minute_feats = lambda day: _orig_mf(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
_orig_price = arena._price
_PC = {}
def _cached_price(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in _PC:
        _PC[key] = _orig_price(D, K, side, mode)
    return _PC[key]
arena._price = _cached_price


def null_day(ctx, sides, rng):
    n = len(sides); best = []
    for _ in range(TRIES):
        s = sorted([(int(rng.integers(LO, HI + 1)), sd, "null") for sd in sides], key=lambda x: x[0])
        got = arena.run_day(ctx, s)
        if len(got) > len(best):
            best = got
        if len(got) == n:
            return best
    missing = list(sides)
    for t in best:
        missing.remove(t["side"])
    for sd in missing:
        for _ in range(200):
            cand = sorted([(int(t["i_in"]) - 1, t["side"], "null") for t in best] + [(int(rng.integers(LO, HI + 1)), sd, "null")], key=lambda x: x[0])
            got = arena.run_day(ctx, cand)
            if len(got) == len(best) + 1:
                best = got; break
    return best


info = json.load(open(os.path.join(V, "B_miss.json")))
t0 = time.time()
rows = []
for sp in ("found", "judged"):
    for d, sides in info["idea_days"][sp]:
        ctx = arena.context(d)
        for s in SEEDS:
            for t in null_day(ctx, sides, np.random.default_rng(s * 100003 + int(d.replace("-", "")))):
                rows.append(dict(seed=s, split=sp, day=d, ret=t["ret"]))
        _PC.clear()
    print(sp, f"{time.time() - t0:.0f}s", flush=True)
N = pd.DataFrame(rows)
N.to_parquet(os.path.join(V, "B_tr_null30.parquet"))
I = pd.read_parquet(os.path.join(V, "B_tr_idea.parquet"))


def agg(T):
    dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1))
    return len(T), T.ret.mean(), dd.sum()


out = []
for sp in ("found", "judged"):
    n_i, pt_i, ds_i = agg(I[I.split == sp])
    S = [agg(g) for _, g in N[N.split == sp].groupby("seed")]
    pt = np.array([x[1] for x in S]); ds = np.array([x[2] for x in S])
    out.append(dict(split=sp, idea_trades=n_i, idea_per_trade=round(pt_i, 2), idea_day_sum=round(ds_i, 1),
                    null_trades=round(np.mean([x[0] for x in S]), 1), null_pt_mean=round(pt.mean(), 2), null_pt_sd=round(pt.std(ddof=1), 2),
                    null_ds_mean=round(ds.mean(), 1), null_ds_sd=round(ds.std(ddof=1), 1),
                    rank_pt=f"{int((pt >= pt_i).sum())}/{len(pt)} seeds >= idea", rank_ds=f"{int((ds >= ds_i).sum())}/{len(ds)} seeds >= idea",
                    z_pt=round((pt_i - pt.mean()) / pt.std(ddof=1), 2), z_ds=round((ds_i - ds.mean()) / ds.std(ddof=1), 2)))
pd.set_option("display.width", 250)
print(pd.DataFrame(out).to_string(index=False))
print(f"{time.time() - t0:.0f}s")
