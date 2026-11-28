"""F3 (theme regime): F2 plus the 60-minute 0.5-sigma stretch under the full switch (calm fade, busy follow) on both
day types. More trades. See regime_lib.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regime_lib as R
signals = R.make([(10, 0.2, 0.3, 9.0, ("normal",)), (10, 0.2, 0.3, 0.7, ("expiry",)), (60, 0.5, 0.3, 0.7, ("normal", "expiry"))])
