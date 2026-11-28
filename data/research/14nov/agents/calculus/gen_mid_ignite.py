"""calculus finalist: ignition (velocity and acceleration agree) in the cheap-carry hours. The smoothed future's
5-minute one-sided quadratic fit has velocity >= 2 sigmas of the 5-minute move and curvature >= 1 sigma the same way,
while the 30-minute displacement is still under 0.3 day sigmas (the move is young): buy in its direction, 10:00 to
13:30 only (s10: an option buyer's residual carry per trade is about half there of what it is at the open and close).
At most one signal per side per 20 minutes; the champion's normal-day exits. Normal days only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import calc


def signals(ctx):
    if ctx["D"]["dte0"]:
        return []
    F = calc.features(ctx)
    return calc.ignite(F, w=300, v0=2.0, a0=1.0, Lq=1800, q=0.3, gap=1200, t0=2700, t1=15300)
