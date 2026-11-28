"""exits_trend finalist F3: the 20-minute breakout (fam.sig_brk W=1200 vmin=40 gap=900) on NORMAL days with a fixed
5-minute hold (no trail, no floor, -30 % premium stop), traded only when trends have been paying: the forward points a
plain 20-minute breakout on 1-minute closes earned with a 60-minute hold over the PRIOR 10 sessions are > 0
(tf_regime.regime; lab1s.meta 1-minute bars of earlier sessions only, known before the open). Tuned on found only."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fam
from tf_regime import regime

EXIT = dict(hold=300, sl=0.30, trail=999.0, floor=None, ptrail=False)


def signals(ctx):
    D, X = ctx["D"], ctx["X"]
    if D["dte0"]:
        return []
    r = regime(ctx["day"], K=10, H=60)
    if not (r == r and r > 0):
        return []
    return [(i, s, "brk_tf_t300w", dict(EXIT)) for (i, s, t) in fam.sig_brk(D, X, W=1200, vmin=40.0, gap=900)]
