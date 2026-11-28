"""reentry: K=0.20, W=1800, anchors champion + fade, chained, skip SL; the re-entry's trail widened to 60 forward points."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\reentry")
import rx_core
signals = rx_core.make(K=0.20, W=1800, bases=("champ", "fade"), chain=True, skip_sl=True, exits=dict(trail=60.0))
