"""greeks_select finalist F2 - as gen_gk_mom.py (F1) but WITHOUT the gamma term on normal days (EG = delta-weighted
expected move minus theta and spread only), to test whether the realised-gamma credit matters. Expiry part as F1."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/greeks_select")
from gk import make
_n = make(mode="mom", W=20, g=0.10, dt=0.52, days="normal", gamma=False)
_e = make(mode="mom", W=20, g=0.30, dt=0.80, days="expiry")


def signals(ctx):
    return _e(ctx) if ctx["D"]["dte0"] else _n(ctx)
