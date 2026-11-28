"""auditor generator wrapper: gens.fade20 (see gens.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gens


def signals(ctx):
    return gens.fade20(ctx)
