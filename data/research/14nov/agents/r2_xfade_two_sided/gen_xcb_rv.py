"""r2_xfade_two_sided finalist: the CONFIRMATION fade of a day-extreme break, on the reversion ladder (normal days).

Event: the round-1 xfade break (gen_lib docstring: a compressed W = 5/10/20/30-minute box broken by 2 points, the break
also a new high / low of the day so far). Do NOT trade the break second. Wait for the first 1-minute close (second
60m+59) within 15 minutes at which the smoothed forward is back INSIDE the broken box (below the frozen box high after
an upside break, above the frozen box low after a downside break), and buy against the break there.
Exit: the reversion ladder (exits_fade): target +20 % of premium, stop 25 %, 45-minute clock, no trail, no floor.
Why: the round-1 fade lives in the first seconds after the break (120 s late it lost); entering on a confirmed
failure is meant to keep the edge when the entry is late. Found: +0.75 % a trade, 2.7 a day; 120 s late +0.73.
Rows <= i only (the box and the minute close are known at the entry second)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as XL


def signals(ctx):
    D = ctx["D"]
    if D["dte0"] or not ctx["meta"].get("em"):
        return []
    fs = D["fs"]; out = []
    for e in XL.events(ctx):
        if not e["xday"]:
            continue
        j = XL.conf_back(fs, e)
        if j is not None:
            out.append((j, XL.opp(e["bside"]), "xcb", dict(XL.RV)))
    return out
