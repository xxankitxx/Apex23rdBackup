"""FINALIST 2: gen_cwab_nf (call-wall abandon + bullish near-the-money writer flow, expiry days) with a 30-minute
time stop (the hold plateau 1800-2700 s on the found split); everything else the expiry ladder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_cwab_nf


def signals(ctx):
    return [(s[0], s[1], s[2], {"hold": 1800}) for s in gen_cwab_nf.signals(ctx)]
