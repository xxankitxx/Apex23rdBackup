"""s12: how faithful is s09's replica of the fade? 6 Nov 2026 is a DISCOVERY session (not sealed) that also exists in the
per-second broker history. The replica is run on it, with the last traded price and with a 3-second mean, and set
beside the engine's own n02_ctl_mr trades of that day (futures points from fut_in / fut_out). One day: a calibration
of the measuring stick, not a result."""
import glob
import os
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import numpy as np
import pandas as pd
import s09_hist_fade as S

pd.set_option("display.width", 200)
day = "2026-11-06"
assert day in S.DISCOVERY_IN_HISTORY and day not in S.SEALED
f = [x for x in glob.glob(os.path.join(S.H, "fut_*.parquet")) if os.path.basename(x)[:-8].split("_")[-1] == day][0]
d = pd.read_pickle(os.path.join(S.OUT, "o_cells.pkl"))
e = d[(d.book == "n02_ctl_mr") & (d.day == day)].copy()
e["fpts"] = (e.fut_out - e.fut_in) * np.where(e.rr == "CE", 1.0, -1.0)
e["i_in"] = (e.sod_in - (9 * 3600 + 15 * 60)).round().astype(int)
print(f"engine n02_ctl_mr {day}: {len(e)} trades, futures points sum {e.fpts.sum():+.1f}, mean {e.fpts.mean():+.3f}, wins {(e.fpts > 0).mean():.3f}, "
      f"range mode on in {int(e.c_rm_on.fillna(False).sum())}")
for sm, proxy in ((0, "close"), (0, "hl2"), (3, "close"), (5, "close")):
    r = pd.DataFrame(S.run_day(day, f, sm, proxy))
    near = sum(1 for i in r.i_in if (abs(e.i_in - i) <= 3).any())
    near10 = sum(1 for i in r.i_in if (abs(e.i_in - i) <= 10).any())
    same_dir = 0
    for _, x in r.iterrows():
        m = e[(e.i_in - x.i_in).abs() <= 3]
        if len(m) and ((m.rr.iloc[0] == "CE") == (x["dir"] > 0)):
            same_dir += 1
    print(f"replica price={proxy} smooth={sm}: {len(r)} trades, futures points sum {r.pts.sum():+.1f}, mean {r.pts.mean():+.3f}, wins {(r.pts > 0).mean():.3f}, "
          f"range mode on in {int(r.rm.sum())}; entries within 3 s of an engine entry: {near} ({same_dir} of them the same side), within 10 s: {near10}")
