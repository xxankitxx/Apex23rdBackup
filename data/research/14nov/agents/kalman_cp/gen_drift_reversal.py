"""Drift-reversal book (kalman_cp finalist 2): two detectors of a fresh, statistically clear change of the
forward's drift, in one book (one position at a time).

  normal days: (a) the Kalman drift z-score (local-level filter on standardised 15-s returns, drift noise
               1/40^2, i.e. a ~10-minute memory) crosses +-2.0 having been on the other side of zero within the last
               10 minutes; (b) the CUSUM drift reversal of gen_cusum_flip.py (k 0.25, h 6)
  expiry days: (b) only (the Kalman start lost on expiry days in every found variant)
Buy in the direction of the new drift; the champion's exit ladder for the day type."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kcp


def signals(ctx):
    b = kcp.sig_cusum(ctx, s=15, k=0.25, h=6.0, mode="flip")
    if ctx["D"]["dte0"]:
        return b
    a = kcp.sig_kts(ctx, s=15, tau=40, h=2.0)
    return sorted(a + b, key=lambda x: x[0])
