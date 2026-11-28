"""gamma_rent finalist 1 - the theme as written: buy when the last 15 minutes' realised vol (15-s returns, trading
clock) is at least the day's model IV (cheap gamma: rent covered), side = the 15-minute trend, default ladder, every
minute the state holds (one position at a time, the harness's cooldown). Price-only: runs on every split."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/gamma_rent")
from gr_gen import make
signals = make(N=15, thr=1.0, iv="model", dirn="trend", L=15)
