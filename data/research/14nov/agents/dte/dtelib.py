"""Days-to-expiry signal library. Every rule reads D["fs"] rows <= i only (i = the last second of a minute), and the
day's facts known before the open (sessions to expiry, the one-sigma day move em from the 20-session realised vol)."""
import numpy as np


def move_events(ctx, L=30, z=0.45, m0=20, m1=330, gap=None):
    """(i, s): the L-minute move of the smoothed forward is at least z day-sigmas (s=+1 up, -1 down), read at each
    minute's last second; at most one per side per `gap` minutes (default L)."""
    D = ctx["D"]; em = ctx["meta"].get("em")
    if not em or not np.isfinite(em):
        return []
    fs = D["fs"]; W = 60 * L; gap = 60 * (gap or L)
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for m in range(max(m0, L), m1):
        i = 60 * m + 59
        a, b = fs[i], fs[i - W]
        if not (a == a and b == b):
            continue
        mv = a - b
        s = 1 if mv >= z * em else (-1 if mv <= -z * em else 0)
        if s and i - last[s] >= gap:
            out.append((i, s)); last[s] = i
    return out


def sig_dte(ctx, dtes, mode, L=30, z=0.45, m0=20, m1=330, exits=None, tag=None):
    """mode 'mom' buys the direction of the move, 'fade' buys against it, only on sessions whose dte is in dtes."""
    if ctx["D"]["dte"] not in dtes:
        return []
    tag = tag or f"{mode}{ctx['D']['dte']}"
    out = []
    for i, s in move_events(ctx, L, z, m0, m1):
        up = (s > 0) if mode == "mom" else (s < 0)
        side = "CE" if up else "PE"
        out.append((i, side, tag, exits) if exits else (i, side, tag))
    return out


LOOSE = dict(sl=0.25, trail=60.0, hold=3600, floor=None)
H60 = dict(sl=0.30, trail=999.0, hold=3600, floor=None)
