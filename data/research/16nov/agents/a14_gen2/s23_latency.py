"""s23: how much does the fade depend on being filled at once? The replica (s09.core) on the engine's own recorded
seconds for the 12 discovery sessions in fastlab's cache (quote mid for signal and fill, range mode on Nifty spot;
s14 showed it tracks the engine's book: day-sum correlation +0.79). The only thing changed here is the time between
the signal and the fill: 1 s (the replay), 2, 3, 5 and 10 s (the live engine's late-look limit is 10 s; on 9 Nov the
engine's step took 3 to 7 s). Futures points a trade, range mode on and off.
Reads data/research/fastlab/<day>.npz read-only, discovery days only."""
import os
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import numpy as np
import pandas as pd
import s09_hist_fade as S

pd.set_option("display.width", 220)
CACHE = r"D:\ApexOptions\data\research\fastlab"
DISC = ["2026-10-19", "2026-10-21", "2026-10-26", "2026-10-27", "2026-10-29", "2026-11-03", "2026-11-04", "2026-11-06", "2026-11-09",
        "2026-11-11", "2026-11-12", "2026-11-13"]
n = S.T_FLAT - S.T0 + 1
data = {}
for day in DISC:
    assert day not in S.SEALED
    with np.load(os.path.join(CACHE, day + ".npz"), allow_pickle=False) as z:
        fmid = z["fmid"].astype(float)[:n]
        spot = z["sis"].astype(float)[:n, 2]
    P = fmid.tolist()
    A, last, lt = [0] * n, np.nan, -10 ** 9
    for i in range(n):
        v = P[i]
        if v == v:
            last, lt = v, i
        P[i] = last; A[i] = i - lt
    data[day] = (P, A, pd.Series(spot).ffill(limit=30).tolist())
rows = []
for delay in (1, 2, 3, 5, 10):
    r = pd.concat([pd.DataFrame(S.core(day, P, A, 5, RP, None, delay)) for day, (P, A, RP) in data.items()], ignore_index=True)
    on, off = r[r.rm], r[~r.rm]
    ds = on.groupby("day").pts.sum()
    rows.append({"fill delay s": delay, "trades": len(r), "all pts": r.pts.mean(), "ON trades": len(on), "ON pts": on.pts.mean(), "ON win": (on.pts > 0).mean(),
                 "ON days up": int((ds > 0).sum()), "ON days down": int((ds < 0).sum()), "OFF trades": len(off), "OFF pts": off.pts.mean()})
print(pd.DataFrame(rows).round(3).to_string(index=False))
print("\n(a fade needs about +0.6 futures points a trade to pay the option's spread, about +1.3 to pay spread and charges)")
