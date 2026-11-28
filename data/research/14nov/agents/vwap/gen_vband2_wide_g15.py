"""VWAP band fade, wide trail, more trades (theme vwap, finalist 3). As gen_vband2_wide but a side may re-fire after
15 minutes instead of 30 (more trades a day)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\vwap")
import vwap_lib as VL, sigs as S


def signals(ctx):
    V = VL.vwap(ctx)
    ex = None if ctx["D"]["dte0"] else dict(trail=80.0)
    return S.fade(ctx, V, unit="sd", z=2.0, t0=1800, t1=16200, gap=900, ex=ex, tag="vband2wg")
