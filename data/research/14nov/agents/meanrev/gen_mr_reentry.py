"""meanrev finalist (normal days only; no expiry-day trades): Bollinger re-entry on realised vol (OU z of the forward vs its EMA(300 s), z0 2.5, back inside 1.25); 09:45-14:00; 30-min clock.
Exits: the champion's normal ladder (15 % stop, 40-pt trail, ramp floor) with the clock shortened to the reversion
scale. Built from mr_lib.py (all inputs causal). Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mr_lib

P = dict(kind='re', tau=300, z0=2.5, f=0.5, t0=1800, t1=17100, hold=1800)
signals = mr_lib.make(P)
