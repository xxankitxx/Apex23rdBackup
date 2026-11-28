"""PLACEBO for the reentry rule: the same trigger (K=0.20 day-sigma against the anchor within 30 min -> follow) but
the anchors are clock times every 600 s, side = the 20-minute move, no trade behind them. Not chained."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\reentry")
import rx_core
signals = rx_core.make(K=0.20, W=1800, bases=("pseudo",), chain=False, skip_sl=True)
