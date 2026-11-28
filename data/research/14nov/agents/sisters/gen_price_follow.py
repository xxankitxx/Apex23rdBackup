"""sisters CONTROL: the same follow rule with NO sister input (price only), to measure what the sisters add. Runs only
on sessions with captured minute data (same sessions as the sister rules)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import gen_lib as G


def signals(ctx):
    if ctx["D"]["dte0"]:
        return G.follow(ctx, 15, 0.4, None, tag="px_exp")
    return G.follow(ctx, 20, 0.5, None, tag="px")
