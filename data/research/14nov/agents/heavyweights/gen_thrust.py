"""heavyweights / gen_thrust: the heavyweight BREADTH THRUST.
thrust = the mean, over the last W minutes, of the basket's 1-minute Nifty-weighted breadth (each of the 14
heavyweights scores +1 if it rose that minute, -1 if it fell, weighted by its Nifty weight; -1 .. +1). A thrust of
+B means nearly every heavyweight rose minute after minute.
  normal days: FADE it (an up-thrust -> buy a PUT, a down-thrust -> a CALL): the crowd's last push exhausts.
  expiry days: FOLLOW it (MODE_E = "follow"), or skip (None).
First minute of each thrust, at most one per 20 minutes per side, from 09:25. DELAY seconds after the minute's close
(0 = at the close; 60 = one minute later, which de-correlates the entry from any stale option close at the signal
minute). Exits: the harness default ladder for the day type unless LAD_N / LAD_E say otherwise.
Uses ctx["M"] rows <= m only; sessions without captured data trade nothing."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np
import hwlib

W = 5
B = 0.6
MODE_N = "fade"
MODE_E = None
LAD_N = {}
LAD_E = {}
DELAY = 0
GAP = 20


def signals(ctx):
    M = ctx.get("M")
    if M is None or not len(M):
        return []
    exp = bool(ctx["D"]["dte0"])
    mode = MODE_E if exp else MODE_N
    if mode is None:
        return []
    g = hwlib.feats(M)
    th = g.hw_brd1.fillna(0.0).rolling(W, min_periods=max(2, W // 2)).mean().to_numpy()
    up, dn = th >= B, th <= -B
    ex = LAD_E if exp else LAD_N
    sig = hwlib.edges(g, dn, up, GAP, "hw_thrust_fade", ex, tmin=10) if mode == "fade" else \
        hwlib.edges(g, up, dn, GAP, "hw_thrust_follow", ex, tmin=10)
    return [(i + DELAY, s, t, e) for i, s, t, e in sig]
