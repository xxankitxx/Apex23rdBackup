"""Index-level checks on the PRE-HOLDOUT four-year set (1-minute futures, expiry days Nov 2022 - 13 Nov 2024):
(1) the opening-range first close beyond the 15-minute range: does the index come back (fade) - by break buffer;
(2) the momentum rule z10 >= 0.3: forward move by realised/implied tercile (rv from 1-minute returns of the last
15 bars vs the model IV). Nothing from the holdout year or later is read."""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import h4

S = [d for d in pickle.load(open(h4.PKL, "rb")) if d["day"] < "2024-11-14" and d.get("em") and d.get("vix")]
YEAR_S = 365.0 * 86400.0
rows = []; mrows = []
for d in S:
    c = np.asarray(d["c"], float); em = float(d["em"]); n = len(c)
    hi, lo = c[:15].max(), c[:15].min()          # bars 09:15..09:29 closes
    for b in (0.0, 0.03, 0.06, 0.1):
        for side, cond in (("PE", c > hi + b * em), ("CE", c < lo - b * em)):
            k = np.flatnonzero(cond[15:325])
            if len(k):
                j = 15 + k[0]
                sg = -1 if side == "PE" else 1          # fade direction
                r = dict(day=d["day"], exp=bool(d["dte0"]), buf=b, side=side, bar=j)
                for H in (10, 20, 30):
                    r[f"f{H}"] = sg * (c[min(j + H, n - 1)] - c[j]) / em
                seg = sg * (c[j:min(j + 20, n - 1) + 1] - c[j]) / em
                r["mfe20"] = seg.max(); r["mae20"] = -seg.min()
                rows.append(r)
    # momentum z10 >= 0.3 edges with an rv measure
    iv = d["vix"] / 100.0
    lr = np.diff(c, prepend=np.nan)
    rv15 = pd.Series(lr * lr).rolling(15, min_periods=10).sum().pow(0.5).to_numpy()
    em15 = c * iv * np.sqrt(900.0 / YEAR_S)
    z = np.full(n, np.nan); z[10:] = (c[10:] - c[:-10]) / em
    prev = {1: False, -1: False}; last = {1: -99, -1: -99}
    for j in range(10, min(325, n - 1)):
        for sg in (1, -1):
            on = sg * z[j] >= 0.3
            if on and not prev[sg] and j - last[sg] >= 10:
                last[sg] = j
                mrows.append(dict(day=d["day"], exp=bool(d["dte0"]), sg=sg, bar=j, rvrel=rv15[j] / em15[j],
                                  f20=sg * (c[min(j + 20, n - 1)] - c[j]) / em, f30=sg * (c[min(j + 30, n - 1)] - c[j]) / em,
                                  mfe20=(sg * (c[j:min(j + 20, n - 1) + 1] - c[j]) / em).max(), mae20=-(sg * (c[j:min(j + 20, n - 1) + 1] - c[j]) / em).min()))
            prev[sg] = on
O = pd.DataFrame(rows)
pd.set_option("display.width", 220)
print("opening-range first close beyond, FADE direction (positive = the index came back):")
print(O.groupby(["exp", "buf"]).agg(n=("f20", "size"), days=("day", "nunique"), f10=("f10", "mean"), f20=("f20", "mean"), f30=("f30", "mean"),
                                    hit20=("f20", lambda x: 100 * (x > 0).mean()), mfe=("mfe20", "mean"), mae=("mae20", "mean")).round(3).to_string())
Mo = pd.DataFrame(mrows)
Mo["rv_t"] = Mo.groupby("exp").rvrel.transform(lambda x: pd.qcut(x, 3, labels=["low", "mid", "high"]))
print("\nmomentum z10>=0.3 edges, WITH direction, by realised/implied tercile:")
print(Mo.groupby(["exp", "rv_t"]).agg(n=("f20", "size"), f20=("f20", "mean"), f30=("f30", "mean"), hit20=("f20", lambda x: 100 * (x > 0).mean()),
                                      mfe=("mfe20", "mean"), mae=("mae20", "mean"), rv_med=("rvrel", "median")).round(3).to_string())
E = Mo[Mo.exp]
dd = E.groupby("day").f20.mean()
print("expiry momentum, all: n", len(E), "days", len(dd), "f20", round(E.f20.mean(), 3), "t(days)", round(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), 2))
