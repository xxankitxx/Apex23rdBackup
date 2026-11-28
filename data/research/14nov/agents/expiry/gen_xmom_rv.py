"""FINALIST 2 (expiry agent): expiry-day gamma momentum, gated by realised >= implied volatility.

As gen_xmom.py, and the move must come while the last 15 minutes' realised volatility of the forward (1-second
changes of the 5-s smoothed forward) is at least the model's implied 15-minute move (X em15): long gamma is being
paid for. Fewer, better-scoring trades on the found split; the four-year 1-minute index data shows no direction
benefit from the gate, so this finalist tests whether it adds anything out of sample."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
from gen_mom import make

signals = make(((10, 0.3),), rvmin=1.0, tag="xmom_rv")
