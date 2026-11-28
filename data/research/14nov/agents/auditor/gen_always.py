"""auditor generator wrapper: gens.always (see gens.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gens


def signals(ctx):
    return gens.always(ctx)
