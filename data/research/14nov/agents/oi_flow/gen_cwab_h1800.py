"""gen_cwab with a 30-minute time stop instead of 15 (exit variant; everything else the expiry ladder)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_cwab


def signals(ctx):
    return [(s[0], s[1], s[2], {"hold": 1800}) for s in gen_cwab.signals(ctx)]
