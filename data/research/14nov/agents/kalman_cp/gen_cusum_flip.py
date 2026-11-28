"""CUSUM drift reversal (kalman_cp finalist 1).

Every 15 s: the forward's 15-s return standardised by a causal EWMA volatility (half-life 10 min, seeded from the
day's one-sigma move). A two-sided Page CUSUM (allowance k = 0.25 sigma per step, threshold h = 6) raises an alarm
when the drift changes; both sums reset after each alarm. Buy (CE on an up alarm, PE on a down alarm) only when the
alarm's direction differs from the previous alarm: a detected reversal of the drift. 09:25 to 14:55, at most one
signal per side per 10 min. Both day types; the champion's exit ladder for the day type."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kcp


def signals(ctx):
    return kcp.sig_cusum(ctx, s=15, k=0.25, h=6.0, mode="flip")
