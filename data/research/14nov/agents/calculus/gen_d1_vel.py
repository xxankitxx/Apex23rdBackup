"""calculus finalist: motion persists on the session before expiry (dte 1). While the 40-minute fitted velocity of
the smoothed future (one-sided quadratic fit, endpoint slope) is at least 2 sigmas of the 40-minute move, buy in its
direction at each decision minute when flat (the account takes the first one after its exit + cooldown). Hold capped
at 45 minutes (the carry of a near-expiry option is ~5 % of premium an hour, s10). Other sessions: no trades.
Evidence before pricing (s08, unbiased pooled means): +2.9 / +2.1 / +3.2 % of a day sigma over 30 min on 2022-23,
2023-24 minute bars and the found split. Arena found: -0.79 % a trade."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import calc

EX = dict(hold=2700)


def signals(ctx):
    D = ctx["D"]
    if D["dte0"] or int(D["dte"]) != 1:
        return []
    F = dict(em=calc.em_day(ctx))
    return [(i, s, t, dict(EX)) for i, s, t in calc.vel_follow(ctx, F, 2400, 2.0, False, (1,))]
