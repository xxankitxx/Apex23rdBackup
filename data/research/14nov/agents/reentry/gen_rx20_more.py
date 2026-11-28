"""reentry: K=0.20, W=1800, anchors champion + fade + shadow breakout + shadow new-day-extreme books, chained, skip SL."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\reentry")
import rx_core
signals = rx_core.make(K=0.20, W=1800, bases=("champ", "fade", "brk", "dayx"), chain=True, skip_sl=True)
