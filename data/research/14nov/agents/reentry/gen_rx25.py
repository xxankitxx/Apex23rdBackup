"""reentry: follow the reversal (K=0.25 day-sigma beyond a non-stop exit within 30 min), anchors champion + fade, chained."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\reentry")
import rx_core
signals = rx_core.make(K=0.25, W=1800, bases=("champ", "fade"), chain=True, skip_sl=True)
