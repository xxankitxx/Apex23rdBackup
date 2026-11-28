"""sisters: CO-MOVEMENT FOLLOW. Buy in the direction of a stretched nifty move only while nifty and banknifty
one-minute moves are correlated (30-min correlation > 0.5 normal days, > 0.6 expiry days): normal days a 20-min move
of 0.5 day-sigmas, expiry days a 15-min move of 0.4. Default ladders."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import gen_lib as G


def signals(ctx):
    if ctx["D"]["dte0"]:
        return G.follow(ctx, 15, 0.4, "corr", c0=0.6, tag="corr_exp", tmin=35)
    return G.follow(ctx, 20, 0.5, "corr", c0=0.5, tag="corr", tmin=35)
