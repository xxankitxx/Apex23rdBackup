"""failed_brk 06: the E3 (reversion target) exit in POINTS on the pre-split four-year minute bars (2022-11 .. 2024-11).
target Z = max(0.6*depth - c, 8) pts in the trade's favour (touch of the minute high / low), stop 50 pts against
(about -25 % of an at-the-money weekly premium), else the 45-minute close. Control: the same exit from random minutes
of the same sessions with the same Z (so the exit's own shape is netted out). Normal days only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import lab1s
M = lab1s.meta()
E = pd.read_parquet(os.path.join(HERE, "h4_events_pre.parquet"))
E = E[E.dte > 0]
rng = np.random.default_rng(7)


def sim(m, k, ts, Z, stop=50.0, hold=45):
    b = float(m["basis"])
    c = np.asarray(m["c"], float) - b; h = np.asarray(m["h"], float) - b; l = np.asarray(m["l"], float) - b
    e = c[k]; end = min(len(c) - 1, k + hold, 365)
    for j in range(k + 1, end + 1):
        fav = (h[j] - e) if ts > 0 else (e - l[j])
        adv = (e - l[j]) if ts > 0 else (h[j] - e)
        if adv >= stop:
            return -stop
        if fav >= Z:
            return Z
    return ts * (c[end] - e)


rows = []
for r in E.itertuples():
    m = M[r.day]; ts = -r.sg
    Z = max(0.6 * r.depth - r.c, 8.0) if r.depth == r.depth else 8.0
    g = sim(m, int(r.k), ts, Z)
    kr = int(rng.integers(30, 330)); tr = 1 if rng.random() < 0.5 else -1
    rows.append(dict(fam=r.fam, c=r.c, mb=r.k, em=r.em, ev=g, ctl=sim(m, kr, tr, Z), Z=Z))
R = pd.DataFrame(rows)
R["mid"] = (R.mb >= 90) & (R.mb < 150)
g = R.groupby(["fam", "c"])
print(g.agg(n=("ev", "size"), ev=("ev", "mean"), ctl=("ctl", "mean"), Z=("Z", "mean")).round(2).to_string())
print(R.groupby(["fam", "mid"]).agg(n=("ev", "size"), ev=("ev", "mean"), ctl=("ctl", "mean")).round(2).to_string())
