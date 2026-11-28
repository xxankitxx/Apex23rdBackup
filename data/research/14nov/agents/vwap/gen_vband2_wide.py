"""VWAP band fade with a wide trail (theme vwap, finalist 2). Entries exactly as gen_vband2 (2-sigma session VWAP band,
fade toward VWAP, 09:45-13:45, one per side per 30 min). Exits: the champion's normal-day ladder with the forward-point
trail widened from 40 to 80 (a reversion needs room: the 40-point trail cut trades that later reverted); expiry days
keep the champion's expiry ladder unchanged."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\vwap")
import vwap_lib as VL, sigs as S


def signals(ctx):
    V = VL.vwap(ctx)
    ex = None if ctx["D"]["dte0"] else dict(trail=80.0)
    return S.fade(ctx, V, unit="sd", z=2.0, t0=1800, t1=16200, gap=1800, ex=ex, tag="vband2w")
