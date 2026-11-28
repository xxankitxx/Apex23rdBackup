"""reentry variant rx20: K=0.20, W=1800, anchors champion + fade, chained, skip SL."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\reentry")
import rx_core
signals = rx_core.make(K=0.20, W=1800, bases=("champ", "fade"), chain=True, skip_sl=True)
