"""CONTROL (not an idea): expiry days, an entry every 300 s alternating CE / PE, with finalist 3's exits
(tp 6 %, sl 10 %, hold 300 s, cool 30 s). Says how much of an expiry scalp's result the exit shape alone makes."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from p4_grid_lib import X_
EXIT = X_(dict(tp=0.06, sl=0.10, hold=300))


def signals(ctx):
    if not ctx["D"]["dte0"]:
        return []
    return [(i, "CE" if (i // 300) % 2 == 0 else "PE", "rnd", EXIT) for i in range(600, 19200, 300)]
