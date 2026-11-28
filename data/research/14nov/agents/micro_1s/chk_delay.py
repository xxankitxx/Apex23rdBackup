"""micro_1s check 2 (found days only): how fast does the burst-fade edge decay if the fill is delayed by d seconds?
L = 30 s burst events (ev1), fade side, 120-s time exit, real-IV and model prices, delays 0..60 s; plus the raw
future's own reversion (points, fade direction) and the 5-s EMA's lag at the signal."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL
N = arena.N; H = arena.HALF
E = pd.read_parquet(os.path.join(HERE, "ev1_found.parquet"))
E = E[(E.exp == 0) & (E.L == 30)]
days = sorted(E.day.unique())[1::3][:30]          # a different third of the found days from chk_iv
DL = (0, 2, 5, 10, 20, 30, 60)
rows = []
for d in days:
    ctx = arena.context(d); D = ctx["D"]
    fw = FL._ffill0(D["fwd"]); fs = D["fs"]
    cache = {}
    for r in E[E.day == d].itertuples():
        i = int(r.i); side = "PE" if r.sg > 0 else "CE"; s = -r.sg
        K = arena.pick_strike(D, i, side, 0.52)
        if K is None:
            continue
        if (K, side) not in cache:
            cache[(K, side)] = (arena.realiv_series(D, K, side), arena.model_series(D, K, side))
        pr, pm = cache[(K, side)]
        if pr is None:
            continue
        x = dict(day=d, lag=float(r.sg * (fw[i] - fs[i])))
        for dl in DL:
            a = i + 1 + dl; b = min(a + 120, N - 1)
            x[f"real{dl}"] = 100 * (pr[b] * (1 - H) / (pr[a] * (1 + H)) - 1)
            x[f"model{dl}"] = 100 * (pm[b] * (1 - H) / (pm[a] * (1 + H)) - 1)
            x[f"pts{dl}"] = s * (fw[b] - fw[a])
        rows.append(x)
R = pd.DataFrame(rows)
print("events", len(R), "days", R.day.nunique(), " raw future minus its 5-s EMA at the signal (burst direction): mean", round(R.lag.mean(), 2), "pts")
for dl in DL:
    dm = R.groupby("day")[f"real{dl}"].mean()
    print(f"delay {dl:>2}s: real-IV {R[f'real{dl}'].mean():+.3f} % (day t {dm.mean() / (dm.std() / np.sqrt(len(dm))):+.1f}, win {100 * (R[f'real{dl}'] > 0).mean():.0f} %)"
          f"  model {R[f'model{dl}'].mean():+.3f} %   raw future {R[f'pts{dl}'].mean():+.2f} pts fade-direction over the 120 s")
