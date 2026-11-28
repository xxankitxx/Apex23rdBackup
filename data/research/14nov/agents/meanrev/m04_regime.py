"""meanrev 04 (found split, underlying only): does a causal mean-reversion REGIME measure predict which re-entry fades
revert? For each re-entry event of m02 (tau 300 / 600), at the event second: (1) the variance ratio VR(5) of the
trailing 90 minutes of 1-minute returns (VR < 1 = mean-reverting tape), (2) the AR(1) half-life of the 1-minute
deviation from EMA(tau) over the same 90 minutes, (3) the efficiency ratio of the last hour, (4) the stretch size in
day-sigmas. Outcome = the forward's move in the bet's direction over 600 / 900 / 1800 s (points)."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, pandas as pd
from scipy.signal import lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
Z = np.load(os.path.join(HERE, "cache_found.npz"))
E = pd.read_parquet(os.path.join(HERE, "events2_found.parquet"))
E = E[(E.kind.isin(["reentry", "exhaust"])) & (~E.expd)].copy()
idx = {d: k for k, d in enumerate(Z["days"])}


def ema(x, tau):
    a = 1.0 / tau
    y, _ = lfilter([a], [1, -(1 - a)], x, zi=[(1 - a) * x[0]])
    return y


feat = []
cache = {}
for r in E.itertuples():
    k = idx[r.day]
    if (k, r.p1) not in cache:
        fs = pd.Series(Z["fs"][k].astype(float)).ffill().bfill().to_numpy()
        cache.clear(); cache[(k, r.p1)] = (fs, fs - ema(fs, r.p1))
    fs, d = cache[(k, r.p1)]
    i = r.i
    lo = max(0, i - 5400)
    m1 = fs[lo:i + 1:60]                         # 1-minute samples ending at i
    vr = hl = er = np.nan
    if len(m1) >= 40:
        r1 = np.diff(m1); r5 = m1[5:] - m1[:-5]
        v1 = r1.var(); vr = r5.var() / (5 * v1) if v1 > 0 else np.nan
        dd = d[lo:i + 1:60]
        y, x = dd[1:], dd[:-1]
        b = np.dot(x - x.mean(), y - y.mean()) / max(np.dot(x - x.mean(), x - x.mean()), 1e-9)
        hl = -np.log(2) / np.log(b) if 0 < b < 1 else (0.5 if b <= 0 else 999.0)
        seg = fs[max(0, i - 3600):i + 1:15]
        path = np.abs(np.diff(seg)).sum()
        er = abs(seg[-1] - seg[0]) / path if path > 0 else np.nan
    feat.append((vr, hl, er, r.dev / float(Z["em"][k]) if "dev" in E.columns and Z["em"][k] else np.nan))
E[["vr", "hl", "er", "dz"]] = pd.DataFrame(feat, index=E.index)
E.to_parquet(os.path.join(HERE, "events2_regime.parquet"))
pd.set_option("display.width", 250)
for (kind, p1, p2, p3), G in E.groupby(["kind", "p1", "p2", "p3"]):
    if (kind, p1, p2, p3) not in (("reentry", 300, 2.0, 0.75), ("reentry", 300, 2.5, 0.5), ("reentry", 600, 2.5, 0.5), ("exhaust", 600, 2.0, 0)):
        continue
    print(f"\n== {kind} tau {p1} z0 {p2} f {p3}: n {len(G)}")
    for col in ("vr", "hl", "er"):
        q = pd.qcut(G[col], 3, duplicates="drop")
        g = G.groupby(q, observed=True)
        T = g[["y600", "y900", "y1800"]].mean().round(1); T["n"] = g.size()
        T["t900"] = (g.y900.mean() / (g.y900.std() / np.sqrt(g.size()))).round(2)
        print(col); print(T.to_string())
