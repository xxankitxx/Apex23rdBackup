"""meanrev finalist (normal days only; no expiry-day trades): union of Bollinger re-entry (tau 300 s, z0 2.5, back inside 1.25) and exhaustion (tau 600 s, z 2.0, 60-s velocity turned); 10:00-14:00; 30-min clock.
Exits: the champion's normal ladder (15 % stop, 40-pt trail, ramp floor) with the clock shortened to the reversion
scale. Built from mr_lib.py (all inputs causal). Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mr_lib

P = dict(kind=['re', 'ex'], tau=300, z0=2.5, f=0.5, tau_ex=600, z0_ex=2.0, t0=2700, t1=17100, hold=1800)
signals = mr_lib.make(P)
