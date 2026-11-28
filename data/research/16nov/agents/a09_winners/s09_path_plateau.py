"""s09: are the two exit twins knife-edge settings or plateaus? Book level, on the engine's own c20_9y trades, with the
recorded per-second bid of the held contract (the fastlab day cache, opened READ-ONLY with numpy; 12 discovery
sessions, 16 Nov is not in that cache). A trade keeps its c20_9y exit unless the overlay fires first; a sale fills at
the bid one second after the decision. No knock-on (what the freed account does next is not modelled here).

  TP(X)                 expiry days : sell when the bid is >= entry * (1 + X)
  STALL(AFTER, PK, BAND) normal days: held >= AFTER s, peak bid < entry * (1 + PK), |bid / entry - 1| < BAND -> sell
"""
import os
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

CACHE = r"D:\ApexOptions\data\research\fastlab"
DAYS = [d for d in lab.DISCOVERY if d != "2026-11-16"]
assert not (set(DAYS) & set(lab.SEALED))

df = lab.trades()
y = df[(df.book == "c20_9y") & (df.day.isin(DAYS))].copy()
paths = {}
bad = 0
for day in DAYS:
    with np.load(os.path.join(CACHE, day + ".npz"), allow_pickle=False) as z:
        K = z["K"].astype(int)
        t_open = int(z["t_open"])
        opt = z["opt"]
    for ix, r in y[y.day == day].iterrows():
        k = int(np.where(K == int(r.strike))[0][0])
        s = 0 if r.rr == "CE" else 1
        i0, i1 = int(round(r.t_in - t_open)), int(round(r.t_out - t_open))
        b = opt[i0:i1 + 3, k, s, 0].astype(float)
        a = opt[i0:i1 + 3, k, s, 1].astype(float)
        if np.isfinite(b).sum() < 3:
            bad += 1
            continue
        # forward-fill missing seconds
        for j in range(1, len(b)):
            if not np.isfinite(b[j]):
                b[j] = b[j - 1]
        paths[ix] = (b, i1 - i0)
    del opt
print("c20_9y trades on the 12 cached sessions:", len(y), " with a bid path:", len(paths), " without:", bad)
chk = [(float(np.nanmax(paths[ix][0][:paths[ix][1] + 1])) - y.loc[ix, "entry"], y.loc[ix, "peak_pts"]) for ix in paths]
chk = np.array(chk)
print("check: peak of the cached bid path against the engine's recorded peak_pts: correlation %.3f, median abs difference %.2f pts"
      % (np.corrcoef(chk[:, 0], chk[:, 1])[0, 1], np.median(np.abs(chk[:, 0] - chk[:, 1]))))


def tp_ret(ix, X):
    b, n = paths[ix]
    e = y.loc[ix, "entry"]
    hit = np.where(b[1:n + 1] >= e * (1 + X))[0]
    if len(hit) == 0:
        return None
    j = min(hit[0] + 2, len(b) - 1)
    return 100 * (b[j] / e - 1)


def stall_ret(ix, AFTER, PK, BAND):
    b, n = paths[ix]
    e = y.loc[ix, "entry"]
    if n < AFTER:
        return None
    pk = np.maximum.accumulate(np.nan_to_num(b[:n + 1], nan=-1e9))
    for j in range(AFTER, n):
        if pk[j] / e - 1 < PK and abs(b[j] / e - 1) < BAND:
            return 100 * (b[min(j + 1, len(b) - 1)] / e - 1)
    return None


def table(sub, fn, grid, label):
    rows = []
    for g in grid:
        new, changed, better, worse = [], 0, 0, 0
        byday = {}
        for ix in sub.index:
            if ix not in paths:
                continue
            r0 = sub.loc[ix, "ret_pct"]
            r1 = fn(ix, *g) if isinstance(g, tuple) else fn(ix, g)
            if r1 is not None:
                changed += 1
                better += r1 > r0
                worse += r1 < r0
                byday[sub.loc[ix, "day"]] = byday.get(sub.loc[ix, "day"], 0) + (r1 - r0)
        rows.append(dict(setting=str(g), trades_changed=changed, better=better, worse=worse, days_changed=len(byday),
                         days_better=sum(v > 0 for v in byday.values()), days_worse=sum(v < 0 for v in byday.values()),
                         sum_change=round(sum(byday.values()), 1), worst_day_change=round(min(byday.values()), 1) if byday else 0.0))
    print(label)
    print(pd.DataFrame(rows).to_string(index=False))


ye = y[y.expiry_day]
yn = y[~y.expiry_day]
print()
table(ye, tp_ret, [0.30, 0.40, 0.50, 0.55, 0.60, 0.65, 0.70, 0.80, 0.90, 1.00],
      "== TP(X) on the %d expiry-day trades (4 days). The shadow twin tp_c20_9y uses X = 0.60." % len(ye))
print()
print("   the same overlay on NORMAL days (the twin does not do this; shown to see whether the idea is expiry-specific):")
table(yn, tp_ret, [0.30, 0.40, 0.50, 0.60, 0.70, 0.80], "== TP(X) on the %d normal-day trades (8 days)" % len(yn))
print()
grid = [(a, pk, bd) for a in (600, 900, 1200) for pk in (0.06, 0.08, 0.10) for bd in (0.03, 0.04, 0.06)]
table(yn, stall_ret, grid, "== STALL(AFTER, PK, BAND) on the %d normal-day trades (8 days). The shadow twin st15_c20_9y uses (900, 0.08, 0.04)." % len(yn))
print()
print("   and on EXPIRY days (the twin does not do this; expiry trades already have a 15-minute clock):")
table(ye, stall_ret, [(300, 0.08, 0.04), (450, 0.08, 0.04), (600, 0.08, 0.04)], "== STALL on the %d expiry-day trades" % len(ye))
print()
print("variants in this script: 10 + 6 + 27 + 3 = 46 (robustness of two existing rules, nothing selected from it)")
