"""Finalist 3 (iv_dynamics): option-DEMAND-confirmed continuation, normal days, all day (09:35-14:45).
F1's rule (30-min move >= 0.40 day-sigmas, ATM IV bid >= 0.10 vol points beyond the spot-vol beta) OR the same move
with option volume near the money at >= 1.6 x the day's pace. Champion's normal-day exit ladder. See ivconf.py."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import ivconf
signals = ivconf.make(ZT=0.40, A=0.10, COOL=30, days=("normal",), fallback=True, VP=1.6)
