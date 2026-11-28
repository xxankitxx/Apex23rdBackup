"""r2_orb_late_plus FINALIST 3 (most trades from the plateau): as finalist 2 with two more opening ranges, 75 and 120
minutes (30, 45, 60, 75, 90, 120; the 120-minute range is searched 11:15 .. 14:29). Normal days: the reversion ladder
(stop 25 %, no trail, no floor, 45-minute clock, target 60 % of the range width by delta-gamma). Expiry days: the
30/45/60/90 ranges with the champion's expiry ladder on a 45-minute clock. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus")
import olp

signals = olp.make(ranges=(30, 45, 60, 75, 90, 120), kn="rev45", ke="e45", eranges=(30, 45, 60, 90))
