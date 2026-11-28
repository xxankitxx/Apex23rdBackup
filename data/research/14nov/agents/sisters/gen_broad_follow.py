"""sisters: BROAD-MOVE FOLLOW. Buy in the direction of a stretched nifty move only when banknifty moved with it (in
its own sigma units at least 0.6 of nifty's): normal days a 20-min move of 0.5 day-sigmas, expiry days a 15-min move
of 0.4. The harness's default ladder for the day type. Sessions without captured minute data -> no trades."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import gen_lib as G


def signals(ctx):
    if ctx["D"]["dte0"]:
        return G.follow(ctx, 15, 0.4, "bn_along", tag="broad_exp")
    return G.follow(ctx, 20, 0.5, "bn_along", tag="broad")
