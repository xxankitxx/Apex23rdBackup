"""F1 (r2_expiry_book): the champion's own expiry-day breakout entries (lab1s.sig_exp, as gen_champion.py) with ONE
added exit: the oi_flow writer-flow signal used as an exit for LOSING trades. At each minute end j after the fill,
if the forward is against the trade (sg * (fs[j] - fs[i]) < 0) and the 15-minute change of the chain's put-call OI
ratio has turned against it by 0.10 (CE: dpcr15 <= -0.10; PE: dpcr15 >= +0.10), sell at j (+1 s at the bid).
Everything else is the champion's expiry ladder. Plateau on found: q 0.075 / 0.10 / 0.15 / 0.20 all +28..+41 against
the champion (paired day t 1.2-2.1); q 0.05 -17. Normal days: no signal (this is an expiry-day exit only)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as L


def signals(ctx):
    if not ctx["D"]["dte0"]:
        return []
    return L.apply_exits(ctx, L.champ(ctx), q=0.10)
