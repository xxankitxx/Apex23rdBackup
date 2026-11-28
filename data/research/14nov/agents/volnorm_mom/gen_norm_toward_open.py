"""volnorm_mom finalist B (normal days only): momentum BACK TOWARD THE DAY'S OPEN.

z = mom900 / (rv1800 * sqrt(900)) (15-minute move in local realised sigmas); fo = (fs - day open) / em (the day's
move from the open in one-sigma day moves, em from the prior-day volatility). Buy in the direction of the 15-minute
move when |z| >= 1.0 AND that move points back toward the open while the day is 0.2 to 0.6 day-sigmas away from it
(-0.6 <= fo * sign(z) <= -0.2). Read at each minute's last second; fires every minute the condition holds.
Default normal-day exits. Price only (no captured minute data), so it runs on every session.
Every input reads rows <= i."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\volnorm_mom")
import numpy as np
import vm

L, TH, C0, C1 = 900, 1.0, 0.2, 0.6


def signals(ctx):
    D = ctx["D"]; meta = ctx["meta"]
    if D["dte0"] or not meta.get("em") or meta.get("open") is None:
        return []
    z = vm.zser(ctx, L, "R")
    fs = D["fs"]; op = float(meta["open"]); em = float(meta["em"])
    out = []
    for i in vm.minutes(1, 345):
        zi = z[i]; f = fs[i]
        if not (zi == zi and f == f) or abs(zi) < TH:
            continue
        s = 1.0 if zi > 0 else -1.0
        x = (f - op) / em * s
        if -C1 <= x <= -C0:
            out.append((i, "CE" if s > 0 else "PE", "vnm_tw"))
    return out
