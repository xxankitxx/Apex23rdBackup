"""item 2: the S10 fade of tod_regimes/gen_tod_minimal.py as a union over z = 0.15, 0.175, 0.20, 0.225, 0.25.

Rule (unchanged apart from z): read at each minute's last second; when the 10-minute move of the smoothed forward is
at least z day-sigmas (meta em), FADE it (buy the put after a rise, the call after a fall), 09:45-13:00 only, each z
level at most one signal per side per 10 minutes (its own gap). The union means the book fades the stretch at every
level from 0.15 to 0.25 sigma: the first level to fire takes the trade, a deeper level can fire again after that
trade is closed. No S60 follow (it failed judged). The champion's exit ladder for the day type."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\tod_regimes")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import families as F

ZS = (0.15, 0.175, 0.20, 0.225, 0.25)
T0945, T1300 = 1800, 13500


def signals(ctx):
    em = ctx["meta"].get("em")
    if not em or em != em:
        return []
    fs = ctx["D"]["fs"]
    out = []
    for z in ZS:
        for i, s in F.stretch(fs, em, 10, z, 600):
            if T0945 <= i < T1300:
                out.append((i, F.side_of(s, "fade"), f"s10f{z}"))
    out.sort(key=lambda x: x[0])
    return out
