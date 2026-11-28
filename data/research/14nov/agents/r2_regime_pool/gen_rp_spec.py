"""r2_regime_pool finalist (spec): a regime-SWITCHED single all-in account. The forward-filtered 2-state HMM
(regime/regime_lib.p_busy on 1-minute closes, hand-set parameters, minutes <= now) picks the family that may open
the one position: the theme's spec: CALM (P<0.3) the fade council (normal: f10 calm stretch fade, orb_late, xfade; expiry: f10); BUSY (P>=0.7) the champion's own entries (+ the 10-min stretch follow on expiry days); between: nothing.
Exits: each family's own (default ladders; xfade its own). Tuned on found only. See rp_gen.py, rp_lib.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rp_gen
BW = {"normal": {"champ", "w60"}, "expiry": {"champ", "w10", "w60"}}
CFG = dict(lo=0.3, hi=0.7, mid="none")
signals = rp_gen.make(**CFG)
