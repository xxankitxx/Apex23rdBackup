"""greeks_select candidate - the EXPIRY-DAY part of gen_gk_mom.py alone (identical signals; its numbers are the
expiry rows of F1). Expiry days only: buy WITH the 20-minute move, deep in the money (dt 0.80), when the option's
expected gain over 30 minutes from its own greeks,
    EG = (delta * 0.25 * |20-min move| + 0.5 * gamma * s_min^2 * 30 - |theta per min| * 30) / premium - spread,
is at least 0.30. In practice it fires mostly after 14:00, when gamma per rupee of premium is largest. Lottery-shaped:
median trade about -1 %, a few +60..+125 % premium-trail exits carry the sum. Normal days: no signal."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/greeks_select")
from gk import make
signals = make(mode="mom", W=20, g=0.30, dt=0.80, days="expiry")
