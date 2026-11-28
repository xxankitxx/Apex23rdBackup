"""Finalists A + B in one book: orb_late on normal days, the three fades on expiry days."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\_finalists")
import gen_fA_orblate as A, gen_fB_fade3x as B


def signals(ctx):
    return sorted(A.signals(ctx) + B.signals(ctx), key=lambda s: s[0])
