"""r2_orb_late_plus FINALIST 1 (the exit swap): gen_orb_late.py's entries unchanged - fade the first minute-end break of
the 30-minute opening range when it comes at or after 10:15 (until 12:59) and of the 60-minute range (until 13:29) -
with the reversion ladder: stop 25 %, no forward trail, no floor, 45-minute clock, target = 60 % of the opening
range's width turned into a premium fraction by delta-gamma at entry (exits_fade's rt60 rule, not re-tuned).
Expiry days: the same entries with the champion's expiry ladder on a 45-minute clock. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus")
import olp

signals = olp.make(ranges=(30, 60), kn="rev45", ke="e45")
