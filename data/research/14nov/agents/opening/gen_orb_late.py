"""Opening theme finalist 3 (the plain opening-range version): fade the first minute-end break of the 30-minute opening
range when it comes at or after 10:15 (until 12:59), and fade the first break of the 60-minute range (until 13:29).
Normal days only, the champion's ladder. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import openlib


def signals(ctx):
    D = ctx["D"]
    if D["dte0"]:
        return []
    fs = D["fs"]; out = []
    for Nm, until, mmin in ((30, 225, 60), (60, 255, 60)):
        br, hi, lo = openlib.orb_breaks(fs, Nm, until)
        for i, dirn in br:
            if i // 60 >= mmin:
                out.append((i, "PE" if dirn == 1 else "CE", f"orb{Nm}"))
    return out
