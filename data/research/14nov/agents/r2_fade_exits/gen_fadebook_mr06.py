"""r2_fade_exits FINALIST 2: the FADE BOOK on reversion exits. Normal days: the four surviving round-1 fades
(opening/gen_orb_late, squeeze/gen_xfade, regime/gen_hmm_fadecalm, heavyweights/gen_thrust; entries unchanged), one
position at a time, all on one ladder: stop 25 %, no forward trail, no floor, 45-minute clock, exit when the forward is
back at its rolling 10-minute mean (r2fx.mr). Expiry days: the HMM calm-state fade on a CARRY clock: stop 25 %, no
trail, no floor, no premium trail, hold = the time that spends 3 % of premium on expiry-day carry (27 %/hr, half
10:00-13:30: about 7 minutes at the open and close, 13 minutes mid-day). Rows <= i only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genlib
signals = genlib.make(normal=[("xf", "R45mr06"), ("ol", "R45mr06"), ("hm", "R45mr06"), ("th", "R45mr06")],
                      expiry=[("hm", "EC3")])
