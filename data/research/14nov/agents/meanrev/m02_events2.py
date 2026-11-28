"""meanrev 02: event study on the UNDERLYING (found split only). m01 showed that fading an OU stretch AT the crossing
loses on the underlying (the move keeps going for minutes). Here: (a) the known window fades (20-min move of 0.6 day
sigma, 60-min of 0.7, read at minute closes) as the calibration; (b) Bollinger RE-ENTRY: z went beyond z0 within the
last tau seconds and now crosses back inside z1 (the stretch has turned); (c) exhaustion by calculus: |z| >= z0 and
the 60-s velocity of the smoothed forward has reversed sign against the stretch (deceleration through zero)."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, pandas as pd
from scipy.signal import lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
Z = np.load(os.path.join(HERE, "cache_found.npz"))
N = Z["fs"].shape[1]
H = (120, 300, 600, 900, 1800, 3600)


def ema(x, tau):
    a = 1.0 / tau
    y, _ = lfilter([a], [1, -(1 - a)], x, zi=[(1 - a) * x[0]])
    return y


def rvar(fs, L=30, W=1800):
    r = np.full(N, np.nan); r[L:] = fs[L:] - fs[:-L]
    return pd.Series(r * r).rolling(W, min_periods=W // 3).mean().to_numpy() / L


def outcome(fs, i, sg, r):
    """sg = +1 means we bet the forward goes UP (a CE)."""
    for h in H:
        j = min(i + h, N - 1)
        seg = fs[i:j + 1]
        r[f"y{h}"] = sg * (fs[j] - fs[i])
        r[f"mfe{h}"] = (sg * (seg - fs[i])).max()
        r[f"mae{h}"] = (-sg * (seg - fs[i])).max()
    return r


rows = []
for k, day in enumerate(Z["days"]):
    fs = Z["fs"][k].astype(float)
    if np.isfinite(fs).sum() < 5000:
        continue
    fs = pd.Series(fs).ffill().bfill().to_numpy()
    expd = bool(Z["expd"][k]); em = float(Z["em"][k])
    base = dict(day=day, expd=expd, dte=int(Z["dte"][k]))
    # (a) window fades at minute closes
    for W, zz in ((20, 0.6), (60, 0.7), (20, 0.4), (60, 0.5), (10, 0.3), (10, 0.4)):
        last = {1: -10 ** 9, -1: -10 ** 9}
        for i in range(W * 60 + 59, 345 * 60, 60):
            mv = fs[i] - fs[i - W * 60]
            sg = -1 if mv >= zz * em else (1 if mv <= -zz * em else 0)
            if sg and i - last[sg] >= W * 60:
                last[sg] = i
                rows.append(outcome(fs, i, sg, dict(base, kind="win", p1=W, p2=zz, p3=0, i=i)))
    v1 = rvar(fs)
    vel = np.full(N, np.nan); vel[60:] = fs[60:] - fs[:-60]
    for tau in (300, 600, 1200, 2400):
        d = fs - ema(fs, tau)
        z = d / np.sqrt(v1 * tau / 2.0)
        z[: max(900, tau)] = np.nan
        for z0 in (2.0, 2.5, 3.0):
            # (b) re-entry: max |z| over the last tau s >= z0 on that side, and z crosses back inside z1
            zmax = pd.Series(z).rolling(tau, min_periods=10).max().to_numpy()
            zmin = pd.Series(z).rolling(tau, min_periods=10).min().to_numpy()
            for z1f in (0.5, 0.75):
                z1 = z1f * z0
                for sgs, ext, inside in ((-1, zmax >= z0, z < z1), (1, zmin <= -z0, z > -z1)):
                    m = ext & inside
                    m &= np.r_[False, ~(inside[:-1])]           # the crossing back
                    last = -10 ** 9
                    for i in np.flatnonzero(m):
                        if i - last < tau or i > 345 * 60:
                            continue
                        last = i
                        rows.append(outcome(fs, i, sgs, dict(base, kind="reentry", p1=tau, p2=z0, p3=z1f, i=i)))
            # (c) exhaustion: still stretched, the 60-s velocity has turned against the stretch
            for sgs, st, turn in ((-1, z >= z0, vel <= 0), (1, z <= -z0, vel >= 0)):
                m = st & turn
                m &= np.r_[False, ~m[:-1]]
                last = -10 ** 9
                for i in np.flatnonzero(m):
                    if i - last < tau or i > 345 * 60:
                        continue
                    last = i
                    rows.append(outcome(fs, i, sgs, dict(base, kind="exhaust", p1=tau, p2=z0, p3=0, i=i)))
E = pd.DataFrame(rows)
E.to_parquet(os.path.join(HERE, "events2_found.parquet"))
pd.set_option("display.width", 250)
for expd in (False, True):
    G = E[E.expd == expd]
    g = G.groupby(["kind", "p1", "p2", "p3"])
    T = g[[f"y{h}" for h in H]].mean().round(1)
    T["n"] = g.size(); T["days"] = g.day.nunique()
    for h in (300, 900, 3600):
        T[f"t{h}"] = (g[f"y{h}"].mean() / (g[f"y{h}"].std() / np.sqrt(g.size()))).round(2)
    T["mfe900"] = g.mfe900.mean().round(1); T["mae900"] = g.mae900.mean().round(1)
    print(f"\n==== {'EXPIRY' if expd else 'NORMAL'} days: mean move in the bet's direction (points)")
    print(T.to_string())
