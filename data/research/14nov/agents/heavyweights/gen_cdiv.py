"""heavyweights / gen_cdiv: the basket carries the day. cdiv = the 14-stock Nifty-weighted basket's move since 09:20
minus the index's move over the same time (Nifty points). When the heavyweights are C day-sigmas ahead of the index on
the day, buy a CALL; C behind, a PUT. First minute of each stretch, at most one per 30 minutes per side, from 09:45.
Exits: the harness default ladder. Rows <= m only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import hwlib

C = 0.25
LAD = {}


def signals(ctx):
    M = ctx.get("M")
    if M is None or not len(M):
        return []
    g = hwlib.feats(M)
    z = g.cdiv / g.em
    return hwlib.edges(g, (z >= C).to_numpy(), (z <= -C).to_numpy(), 30, "hw_cdiv", LAD, tmin=30)
