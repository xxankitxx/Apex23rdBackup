"""item 1 (alternative): CUSUM drift-reversal vote over h 5-7 on 60-s sampled standardised returns (see cvote.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvote


def signals(ctx):
    return cvote.vote(ctx, series="s60")
