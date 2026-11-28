"""heavyweights / gen_thrust_exp: EXPIRY-DAY heavyweight breadth thrust, followed, held 20 minutes.
thrust3 = the mean, over the last 3 minutes, of the basket's 1-minute Nifty-weighted breadth (each of the 14
heavyweights +1 if it rose that minute, -1 if it fell, weighted by its Nifty weight). thrust3 >= +0.6 (about 80 % of
the basket's weight rising, three minutes running) -> buy a CALL; <= -0.6 -> a PUT. First minute of each thrust, at
most one per 20 minutes per side, from 09:25, read at the minute's close (decision second 60 m + 59).
Exit: a fixed 20-minute hold, no stop, no trail (on expiry day the payoff of a follow-through is convex; the default
ladder's 25-point trail and premium trail cut it). Expiry days only; normal days: nothing (the fade on normal days
did not survive a one-minute entry delay). Uses ctx["M"] rows <= m only; no captured data -> no trades."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np
import hwlib

W = 3
B = 0.6
GAP = 20
HOLD = 1800
EX = dict(sl=0.95, trail=9999.0, floor=None, ptrail=False, tp=None, hold=HOLD)


def signals(ctx):
    if not ctx["D"]["dte0"]:
        return []
    M = ctx.get("M")
    if M is None or not len(M):
        return []
    g = hwlib.feats(M)
    th = g.hw_brd1.fillna(0.0).rolling(W, min_periods=2).mean().to_numpy()
    return hwlib.edges(g, th >= B, th <= -B, GAP, "hw_thrust_exp", EX, tmin=10)
