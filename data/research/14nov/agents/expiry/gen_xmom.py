"""FINALIST 1 (expiry agent): expiry-day gamma momentum, ungated.

Expiry days only. At each minute's last second i = 60m + 59 (rows <= i only): the first minute the 10-minute move
of the smoothed forward reaches 0.3 one-sigma day moves (meta em, about 30 Nifty points) -> buy WITH it (CE up,
PE down); at least 10 minutes between two signals of one side. Exits: stop 30 % of premium, trail 40 forward
points, 30-minute clock, the champion's expiry profit floor and premium trail; strike as the champion (|delta| 0.65).
Parameters: look-back 10 min, threshold 0.3, the exit ladder (a plateau on the found split: thresholds 0.25-0.4 and
look-backs 5-20 min all positive; on the gated twin stops 20-40 %, trails 40-60 points and clocks 15-45 min scored
alike, a take-profit or no profit floor scored worse)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
from gen_mom import make

signals = make(((10, 0.3),), rvmin=None, tag="xmom")
