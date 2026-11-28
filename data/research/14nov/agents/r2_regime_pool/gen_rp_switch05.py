"""r2_regime_pool finalist (switch05): a regime-SWITCHED single all-in account. The forward-filtered 2-state HMM
(regime/regime_lib.p_busy on 1-minute closes, hand-set parameters, minutes <= now) picks the family that may open
the one position: the pure switch (no dead band): P(busy) < 0.5 the fade council, >= 0.5 the trend family (champion's entries, w60, and w10 on expiry days).
Exits: each family's own (default ladders; xfade its own). Tuned on found only. See rp_gen.py, rp_lib.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rp_gen
BW = {"normal": {"champ", "w60"}, "expiry": {"champ", "w10", "w60"}}
CFG = dict(lo=0.5, hi=0.5, busy=BW)
signals = rp_gen.make(**CFG)
