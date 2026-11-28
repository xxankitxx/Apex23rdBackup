"""Finalist 1 (iv_dynamics): IV-confirmed continuation, normal days, all day (09:35-14:45).
Buy in the direction of a 30-min move of >= 0.40 day-sigmas when ATM IV rose over the last 15 min by >= 0.10 vol points
MORE than the move normally implies (spot-vol beta fitted once on the found half). Champion's normal-day exit ladder.
Needs the captured option chain: ctx["M"], or, where arena has none but the minute history exists (the recorded window), the same inputs rebuilt by mfeat.py. See ivconf.py."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import ivconf
signals = ivconf.make(ZT=0.40, A=0.10, COOL=30, days=("normal",), fallback=True)
