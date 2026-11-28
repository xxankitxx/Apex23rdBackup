"""micro_1s pricing check (found days only): where does the +0.6 % of the 2-minute burst fade come from?
For the L = 30 s burst events of ev1 on 30 found normal days, the fade-side option's 2-minute return under
  (a) arena real-IV pricing (Black-76 on the per-second future, the contract's IV interpolated between minute closes),
  (b) the model option (constant IV: what the future's move alone pays),
  (c) minute closes only (fill at the first minute-end close after the signal, exit at the minute-end close >= 120 s
      later): at minute ends the real-IV price IS the broker's real 1-minute close, so (c) uses no interpolation.
Also the IV change from entry to exit, and the same for the follow side."""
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
days = sorted(E.day.unique())[::3][:30]
rows = []
for d in days:
    ctx = arena.context(d); D = ctx["D"]
    cache = {}
    for r in E[E.day == d].itertuples():
        i = int(r.i)
        for kind, side in (("fade", "PE" if r.sg > 0 else "CE"), ("follow", "CE" if r.sg > 0 else "PE")):
            K = arena.pick_strike(D, i, side, 0.52)
            if K is None:
                continue
            if (K, side) not in cache:
                cache[(K, side)] = (arena.realiv_series(D, K, side), arena.model_series(D, K, side))
            pr, pm = cache[(K, side)]
            if pr is None:
                continue
            a, b = i + 1, min(i + 1 + 120, N - 1)
            ra = 100 * (pr[b] * (1 - H) / (pr[a] * (1 + H)) - 1)
            rm = 100 * (pm[b] * (1 - H) / (pm[a] * (1 + H)) - 1)
            ma = (a // 60) * 60 + 59 if a % 60 != 59 else a
            mb = ((ma + 120) // 60) * 60 + 59 if (ma + 120) % 60 != 59 else ma + 120
            mb = min(mb, N - 1)
            rc = 100 * (pr[mb] * (1 - H) / (pr[ma] * (1 + H)) - 1)
            rcm = 100 * (pm[mb] * (1 - H) / (pm[ma] * (1 + H)) - 1)
            fw = FL._ffill0(D["fwd"])
            call = side == "CE"
            iva = FL.iv_of(np.array([fw[a]]), K, np.array([D["T"][a]]), np.array([pr[a]]), call)[0]
            ivb = FL.iv_of(np.array([fw[b]]), K, np.array([D["T"][b]]), np.array([pr[b]]), call)[0]
            rows.append(dict(day=d, kind=kind, real=ra, model=rm, close=rc, close_model=rcm, div=100 * (ivb - iva), dF=(fw[b] - fw[a]) * (1 if call else -1)))
R = pd.DataFrame(rows)
print("events", len(R) // 2, "days", R.day.nunique())
print(R.groupby("kind")[["real", "model", "close", "close_model", "div", "dF"]].mean().round(3).to_string())
print("\nwinners %"); print((R.groupby("kind")[["real", "model", "close", "close_model"]].apply(lambda g: (g > 0).mean() * 100)).round(1).to_string())
R.to_parquet(os.path.join(HERE, "chk_iv.parquet"))
