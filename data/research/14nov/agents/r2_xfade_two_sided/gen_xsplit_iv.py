"""r2_xfade_two_sided: the TWO-SIDED book the theme asked for (NOT a finalist: refuted on the found half).
At each day-extreme break, follow it (champion's normal ladder) when the 15-minute ATM-straddle IV change beyond the
spot-vol norm is >= 1.0 residual sd (z15), otherwise fade it (xfade ladder). Found: +0.10 % a trade (follow half
-3.0 %, fade half +0.84 %); every IV threshold and both IV horizons made the follow half lose."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_lib

signals = gen_lib.make(A=1.0, ZC="z15", FOL=None, FAD="XE")
