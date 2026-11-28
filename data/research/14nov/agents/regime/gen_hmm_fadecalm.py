"""F1 (theme regime): fade a 10-minute 0.2-sigma stretch when the 2-state HMM says the tape is CALM (P(busy) < 0.3),
normal and expiry days. See regime_lib.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regime_lib as R
signals = R.make([(10, 0.2, 0.3, 9.0, ("normal", "expiry"))])
