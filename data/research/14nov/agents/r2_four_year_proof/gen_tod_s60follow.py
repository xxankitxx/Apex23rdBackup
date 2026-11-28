"""The S60 follow of tod_regimes/gen_tod_minimal.py on its own: 13:00-14:30, follow a 60-minute move of 0.5 day-sigmas
(one per side per 30 minutes). Both day types, the arena's default ladder."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\tod_regimes")
import tod
signals = tod.make(regimes=[(tod.T1300, tod.T1430, "follow", ["S60"])], z=dict(S60=0.5))
