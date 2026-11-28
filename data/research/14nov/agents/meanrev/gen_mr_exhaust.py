"""meanrev finalist (normal days only; no expiry-day trades): exhaustion: OU z vs EMA(600 s) at least 2.0 on realised vol and the 60-s velocity has turned against it; 10:00-13:30; 30-min clock.
Exits: the champion's normal ladder (15 % stop, 40-pt trail, ramp floor) with the clock shortened to the reversion
scale. Built from mr_lib.py (all inputs causal). Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mr_lib

P = dict(kind='ex', tau=600, z0=2.0, t0=2700, t1=15300, hold=1800)
signals = mr_lib.make(P)
