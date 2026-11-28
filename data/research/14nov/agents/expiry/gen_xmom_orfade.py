"""FINALIST 3 (expiry agent): expiry-day gamma momentum (gen_xmom.py, ungated) + the opening-range first-touch fade.

Second leg: the 15-minute opening range (09:15:00-09:29:59) is known from 09:30; the FIRST minute the index closes
above its high -> buy a put, the first minute it closes below its low -> buy a call (once a side a day), on the
champion's expiry ladder (stop 15 %, trail 25 points, 15-minute clock). Most trades of the three (about 3 a day on
the found split) but the fade leg is knife-edge: requiring the close to clear the range by 3 points turns it
negative on the found split, and on 102 pre-holdout expiry days of 1-minute data the index does NOT come back after
that first close beyond the range. This finalist tests that leg out of sample."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
from gen_xmom_orf import make

signals = make(((10, 0.3),), rvmin=None, orf_exit={}, tag="xmof")
