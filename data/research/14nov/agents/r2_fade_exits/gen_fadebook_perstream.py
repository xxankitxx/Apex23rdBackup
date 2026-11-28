"""r2_fade_exits FINALIST 3: the FADE BOOK with a PER-STREAM ladder (each stream's best on found):
  xfade      -> exit at the rolling 10-minute mean (R45mr06)
  orb_late   -> exit when the forward has come half-way back to the 20-minute mean frozen at entry (R45mf12h)
  hmm calm   -> the champion's own ladder (its entries were built on it; reversion ladders hurt it on found)
  hw thrust  -> exit at the rolling 30-minute mean (R45mr18)
all with stop 25 %, no trail, no floor, 45-minute clock except the hmm leg. Expiry days: the HMM calm fade on the
3 %-carry clock (as finalist 2). One position at a time, earliest signal first. Rows <= i only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genlib
signals = genlib.make(normal=[("xf", "R45mr06"), ("ol", "R45mf12h"), ("hm", "CH"), ("th", "R45mr18")],
                      expiry=[("hm", "EC3")])
