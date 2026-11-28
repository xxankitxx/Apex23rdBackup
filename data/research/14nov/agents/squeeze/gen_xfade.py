"""squeeze agent, finalist 1: the DAY-EXTREME BREAK FADE (normal days only).

Every trailing box of W = 5, 10, 20 and 30 minutes (the smoothed forward's high / low over the previous W seconds,
width <= 1.6 x the day's one-sigma move scaled to W) is frozen the second the forward first pokes out of it; the break
is the first second the forward then clears the frozen edge by 2 points (within 300 s, before falling 2 points back
inside). When that break is ALSO a new high (low) of the day so far, buy AGAINST it: a put on an upside break, a call
on a downside break. At most one break per box size and side per 5 minutes. Exit: sl 10 %, trail 25 forward points,
hold at most 20 minutes, the champion's ramp floor. Expiry days: nothing (the same fade had no edge there on found).
Reads rows <= i only (the box, the day's prior extremes and the break are all known at i)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import sqlib as S

WS = (300, 600, 1200, 1800)
ZMAX = 1.6
EXITS = {"sl": 0.10, "trail": 25.0, "hold": 1200}
MODE = "xday"          # "xday": the break is a new day extreme; "top10": the break sits in the top / bottom 10 % of the day's range


def signals(ctx):
    D = ctx["D"]
    if D["dte0"] or not ctx["meta"].get("em"):
        return []
    fs = D["fs"]
    sig = S.sigma_ps(fs, 3600)
    dhi = pd.Series(fs).cummax().shift(1).to_numpy(); dlo = pd.Series(fs).cummin().shift(1).to_numpy()
    out = []
    for W in WS:
        for (i, side, hb, lb, zr, zrv) in S.break_events(ctx, W, ZMAX, sig=sig):
            if not (dhi[i] == dhi[i] and dlo[i] == dlo[i]):
                continue
            if MODE == "xday":
                ok = fs[i] > dhi[i] if side == "CE" else fs[i] < dlo[i]
            else:
                if not dhi[i] > dlo[i]:
                    continue
                pos = (fs[i] - dlo[i]) / (dhi[i] - dlo[i]) - 0.5
                ok = (pos if side == "CE" else -pos) >= 0.4
            if ok:
                out.append((int(i), "PE" if side == "CE" else "CE", f"xf{W // 60}", dict(EXITS)))
    return sorted(out, key=lambda x: x[0])
