"""gamma_rent finalist 3 - expiry days only: cheap gamma (15-minute realised vol >= the day's model IV), side = the
15-minute trend, with leverage-aware exits: on expiry the option's own percentage volatility is huge, so the stop
is widened to 30 % of premium and the forward trail to max(40, 2 x the realised one-sigma 15-minute move)."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/gamma_rent")
from gr_gen import make
signals = make(N=15, thr=1.0, iv="model", dirn="trend", L=15, volx=(2.0, 0.30), days="expiry")
