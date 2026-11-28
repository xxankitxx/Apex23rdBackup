"""heavyweights / gen_bankrev: bank-rotation reversal. bx60 = how far the six banks of the heavyweight basket
(HDFCBANK, ICICIBANK, SBIN, AXISBANK, KOTAKBANK, BAJFINANCE) moved ahead of the other eight over the last 60 minutes,
in Nifty points, read at each minute's close. When banks ran B day-sigmas ahead of the rest, buy a PUT; when they fell
B behind, buy a CALL (the rotation's last leg tends to give back). First minute of each stretch, at most one per 30
minutes per side, from 10:20. Exits: the harness default ladder for the day type. Uses ctx["M"] rows <= m only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\heavyweights")
import hwlib

B = 0.45


def signals(ctx):
    M = ctx.get("M")
    if M is None or not len(M):
        return []
    g = hwlib.feats(M)
    return hwlib.edges(g, (g.zbx60 <= -B).to_numpy(), (g.zbx60 >= B).to_numpy(), 30, "hw_bankrev", {}, tmin=65)
