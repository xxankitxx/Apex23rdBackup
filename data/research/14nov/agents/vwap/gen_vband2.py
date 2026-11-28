"""VWAP band fade (theme vwap, finalist 1). The Nifty future is 2 standard deviations (the volume-weighted standard
deviation of price around the session VWAP, the textbook "2-sigma VWAP band") away from its session VWAP -> buy toward
VWAP: a put above the upper band, a call below the lower band. First second of each excursion, at most one signal per
side per 30 minutes, 09:45 to 13:45 only. Exits: the champion's ladder for the day type (no override).
Causal: VWAP and its band at row i use rows <= i only (vwap_lib)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\vwap")
import vwap_lib as VL, sigs as S


def signals(ctx):
    V = VL.vwap(ctx)
    return S.fade(ctx, V, unit="sd", z=2.0, t0=1800, t1=16200, gap=1800, ex=None, tag="vband2")
