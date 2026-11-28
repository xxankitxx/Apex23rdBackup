"""r2_orb_late_plus FINALIST 2 (more ranges): one first-break fade per opening range of 30, 45, 60 and 90 minutes,
each kept only when the first minute-end break comes at or after 10:15, searched until range end + 195 minutes
(12:59, 13:14, 13:29, 13:59); one position at a time. Normal days: the reversion ladder (stop 25 %, no trail, no
floor, 45-minute clock, target 60 % of that range's width by delta-gamma). Expiry days: the champion's expiry ladder
on a 45-minute clock. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus")
import olp

signals = olp.make(ranges=(30, 45, 60, 90), kn="rev45", ke="e45")
