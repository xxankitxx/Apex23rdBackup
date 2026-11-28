"""auditor generator wrapper: gens.rand4 (see gens.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gens


def signals(ctx):
    return gens.rand4(ctx)
