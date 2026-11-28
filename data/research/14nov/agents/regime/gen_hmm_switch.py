"""F2 (theme regime): the volatility-regime switch. Normal days: fade a 10-minute 0.2-sigma stretch in the CALM state
(P(busy) < 0.3). Expiry days: the same stretch is faded in the calm state and FOLLOWED in the BUSY state
(P(busy) >= 0.7). See regime_lib.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regime_lib as R
signals = R.make([(10, 0.2, 0.3, 9.0, ("normal",)), (10, 0.2, 0.3, 0.7, ("expiry",))])
