"""item 1 (primary): CUSUM drift-reversal vote over h 5-7 on the AR(1)-whitened 15-s innovations (see cvote.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvote


def signals(ctx):
    return cvote.vote(ctx, series="white")
