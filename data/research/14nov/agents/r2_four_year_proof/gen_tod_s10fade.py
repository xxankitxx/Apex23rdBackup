"""The S10 fade of tod_regimes/gen_tod_minimal.py on its own: 09:45-13:00, fade a 10-minute move of 0.2 day-sigmas
(read at each minute's last second, one per side per 10 minutes). Both day types, the arena's default ladder."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\tod_regimes")
import tod
signals = tod.make(regimes=[(tod.T0945, tod.T1300, "fade", ["S10"])], z=dict(S10=0.2))
