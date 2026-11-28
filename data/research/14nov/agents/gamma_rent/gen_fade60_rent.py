"""gamma_rent finalist 2 - the rent ratio as a gate on the stretched-move fade: when the 60-minute move is at least
0.7 one-sigma day moves AND the last 15 minutes' realised vol is at least the REAL ATM straddle IV of that minute
(the options market has not repriced the move: an overshoot), buy against the move. At most one signal per side
per 60 minutes, default ladder. Needs the broker's minute option bars (M); returns [] where they are missing."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/gamma_rent")
from gr_gen import make
signals = make(N=15, thr=1.0, iv="real", dirn="fade", L=60, z=0.7, gap=3600)
