"""meanrev 01: event study on the UNDERLYING (found split only, no option pricing): after an Ornstein-Uhlenbeck style
stretch (deviation of the smoothed forward from its causal EMA(tau), in units of the deviation's own expected
standard deviation sqrt(var_1s * tau / 2)), how far does the forward revert, by horizon, tau, threshold, day type and
time of day? var_1s = realised variance per second from overlapping 30-s returns over the trailing 30 minutes
(causal), or the implied one (the day's model IV) for comparison."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
Z = np.load(os.path.join(HERE, "cache_found.npz"))
YEAR_S = 365.0 * 86400.0
N = Z["fs"].shape[1]
H = (60, 180, 300, 600, 900, 1800)
TAUS = (180, 300, 600, 1200, 2400)
Z0 = (1.5, 2.0, 2.5, 3.0)


def ema(x, tau):
    a = 1.0 / tau
    o = np.empty_like(x); m = np.nan
    for i, v in enumerate(x):
        if v == v:
            m = v if m != m else m + a * (v - m)
        o[i] = m
    return o


def rvar(fs, L=30, W=1800):
    r = np.full(N, np.nan); r[L:] = fs[L:] - fs[:-L]
    s = pd.Series(r * r).rolling(W, min_periods=W // 3).mean().to_numpy()
    return s / L


rows = []
for k, day in enumerate(Z["days"]):
    fs = Z["fs"][k].astype(float)
    ok = np.isfinite(fs)
    if ok.sum() < 5000:
        continue
    fs = pd.Series(fs).ffill().to_numpy()
    v1 = rvar(fs)
    s_iv = fs * Z["iv"][k] / np.sqrt(YEAR_S)       # implied sigma per second (calendar-time model)
    expd = bool(Z["expd"][k])
    for tau in TAUS:
        m = ema(fs, tau)
        d = fs - m
        zr = d / np.sqrt(v1 * tau / 2.0)
        zi = d / (s_iv * np.sqrt(tau / 2.0))
        for zname, zz in (("rv", zr), ("iv", zi)):
            for z0 in Z0:
                for sg in (1, -1):
                    hit = (sg * zz >= z0)
                    hit[: max(900, tau)] = False
                    e = np.flatnonzero(hit & ~np.r_[False, hit[:-1]])
                    last = -10 ** 9
                    for i in e:
                        if i - last < tau or i > 345 * 60:
                            continue
                        last = i
                        r = dict(day=day, expd=expd, tau=tau, zk=zname, z0=z0, i=i, dev=abs(d[i]), dte=int(Z["dte"][k]))
                        for h in H:
                            j = min(i + h, N - 1)
                            seg = fs[i:j + 1]
                            r[f"y{h}"] = -sg * (fs[j] - fs[i])
                            r[f"mfe{h}"] = (-sg * (seg - fs[i])).max()
                            r[f"mae{h}"] = (sg * (seg - fs[i])).max()
                        rows.append(r)
E = pd.DataFrame(rows)
E.to_parquet(os.path.join(HERE, "events_found.parquet"))
E["tod"] = pd.cut(E.i, [0, 2700, 8100, 15300, 22500], labels=["open<10:00", "10:00-11:30", "11:30-13:30", "13:30+"])
pd.set_option("display.width", 250)
for expd in (False, True):
    G = E[E.expd == expd]
    print(f"\n==== {'EXPIRY' if expd else 'NORMAL'} days: mean fade-direction move (points) by tau x z0 (rv-normalised); n in brackets")
    g = G[G.zk == "rv"].groupby(["tau", "z0"])
    T = g[[f"y{h}" for h in H]].mean().round(1)
    T["n"] = g.size(); T["days"] = g.day.nunique(); T["dev"] = g.dev.mean().round(1)
    T["t300"] = (g.y300.mean() / (g.y300.std() / np.sqrt(g.size()))).round(2)
    T["t900"] = (g.y900.mean() / (g.y900.std() / np.sqrt(g.size()))).round(2)
    print(T.to_string())
    print(f"---- iv-normalised")
    g = G[G.zk == "iv"].groupby(["tau", "z0"])
    T = g[[f"y{h}" for h in H]].mean().round(1)
    T["n"] = g.size(); T["dev"] = g.dev.mean().round(1)
    T["t900"] = (g.y900.mean() / (g.y900.std() / np.sqrt(g.size()))).round(2)
    print(T.to_string())
    print("---- by time of day (rv, z0=2.0)")
    g = G[(G.zk == "rv") & (G.z0 == 2.0)].groupby(["tau", "tod"])
    T = g[[f"y{h}" for h in H]].mean().round(1); T["n"] = g.size()
    print(T.to_string())
