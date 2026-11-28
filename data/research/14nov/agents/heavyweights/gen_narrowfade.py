"""heavyweights / gen_narrowfade: fade a 20-minute index move that the heavyweight basket did NOT carry.
At each minute's close: dN20 = the index's 20-minute move, dH20 = the 14-stock Nifty-weighted basket's move (Nifty
points). If the index rose A day-sigmas or more while the basket rose less than the index (dv20 = dH20 - dN20 <= -V),
buy a PUT; mirror for a fall (basket fell less than the index) -> CALL. First minute of each stretch, at most one per
20 minutes per side, from 09:40. Exits: the harness default ladder (LAD = {}) or a shorter one. Rows <= m only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import hwlib

A = 0.4
V = 0.0
LAD = {}


def signals(ctx):
    M = ctx.get("M")
    if M is None or not len(M):
        return []
    g = hwlib.feats(M)
    up = (g.zN20 <= -A) & (g.zv20 >= V)
    dn = (g.zN20 >= A) & (g.zv20 <= -V)
    return hwlib.edges(g, up.to_numpy(), dn.to_numpy(), 20, "hw_narrowfade", LAD, tmin=25)
