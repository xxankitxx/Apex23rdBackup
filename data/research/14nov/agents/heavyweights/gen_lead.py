"""heavyweights / gen_lead: the heavyweight basket's 1-minute lead over the future.
At the close of each minute (decision second i = 60 m + 59), lead = (Nifty-weighted 14-stock basket move over the last
minute, in Nifty points) - (the future's move over the same minute). When the basket ran ahead of the future by at
least Q day-sigmas, buy the side the basket points to (CE when ahead up, PE when ahead down), hold H seconds, no stop
(fixed-time exit). Every minute that qualifies is a signal; the harness keeps one position at a time and its cooldown.
Uses ctx["M"] rows <= m only. Sessions without captured data: no trades."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import numpy as np
import hwlib

Q = 0.03          # lead threshold, day-sigmas (c_em)
H = 600           # hold, seconds
EX = dict(sl=0.95, trail=9999.0, floor=None, ptrail=False, tp=None, hold=H)


def signals(ctx):
    M = ctx.get("M")
    if M is None or not len(M):
        return []
    g = hwlib.feats(M)
    z = g.hw_lead1 / g.em
    return hwlib.levels(g, (z >= Q).to_numpy(), (z <= -Q).to_numpy(), "hw_lead1", EX)
