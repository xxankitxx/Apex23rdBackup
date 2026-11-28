"""greeks_select finalist F1 - theta-hurdle momentum. At each minute's last second, buy WITH the 20-minute move when
the option's expected gain over a 30-minute horizon, from a Taylor expansion with the strike's own greeks,
    EG = (delta * 0.25 * |20-min move| + 0.5 * gamma * s_min^2 * 30 - |theta per min| * 30) / premium - spread,
clears g (normal days g = 0.10 on an at-the-money strike, dt 0.52; expiry days g = 0.30 on a deep strike, dt 0.80,
because theta there is a large share of an at-the-money premium). s_min = realised per-minute move of the last 15
minutes; theta / gamma on the chain's real ATM IV when the session has it, else the day's model IV. Edge-triggered,
one signal per side per 20 minutes; the champion's exit ladder. Tuned on FOUND only (sweep1 / sweep2)."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/greeks_select")
from gk import make
_n = make(mode="mom", W=20, g=0.10, dt=0.52, days="normal")
_e = make(mode="mom", W=20, g=0.30, dt=0.80, days="expiry")


def signals(ctx):
    return _e(ctx) if ctx["D"]["dte0"] else _n(ctx)
