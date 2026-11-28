"""auditor generator wrapper: gens.ce0930 (see gens.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gens


def signals(ctx):
    return gens.ce0930(ctx)
