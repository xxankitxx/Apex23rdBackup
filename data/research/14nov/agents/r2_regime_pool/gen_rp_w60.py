"""r2_regime_pool finalist (w60): a regime-SWITCHED single all-in account. The forward-filtered 2-state HMM
(regime/regime_lib.p_busy on 1-minute closes, hand-set parameters, minutes <= now) picks the family that may open
the one position: the spec plus the 60-minute 0.5-em stretch FOLLOW (w60) in the busy family on both day types.
Exits: each family's own (default ladders; xfade its own). Tuned on found only. See rp_gen.py, rp_lib.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rp_gen
BW = {"normal": {"champ", "w60"}, "expiry": {"champ", "w10", "w60"}}
CFG = dict(lo=0.3, hi=0.7, mid="none", busy=BW)
signals = rp_gen.make(**CFG)
