"""s08: where does the recorded spot panel (fastlab D["sis"][:, 2], the council LiveDay's D.spot in fastlab) disagree with
the parity forward? Idea C (previous-day levels) reads the spot, so bad spot rows matter for it."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
from apex import fastlab as FL  # noqa: E402

for d in R.days():
    D = FL.load_day(d)
    sp = D["sis"][:, 2].astype(float)
    fw = D["fwd"]
    ok = np.isfinite(sp) & np.isfinite(fw)
    b = float(np.median((fw - sp)[ok]))
    dev = np.where(ok, sp - (fw - b), 0.0)
    bad = np.flatnonzero(np.abs(dev) > 40)
    txt = ""
    if len(bad):
        runs = np.split(bad, np.flatnonzero(np.diff(bad) > 60) + 1)
        txt = "; ".join(f"{FL.hm(r[0])}-{FL.hm(r[-1])} ({len(r)} s, up to {dev[r][np.argmax(np.abs(dev[r]))]:+.0f})" for r in runs[:6])
    in_win = int(((bad >= 2700) & (bad <= 18900 + 2700)).sum())
    print(f"{d}: basis {b:+.1f}; rows with |spot - (forward - basis)| > 40: {len(bad)} ({in_win} between 10:00 and 15:15)  {txt}")
    good = ok & (np.abs(dev) <= 40)
    print(f"      spot hi/lo/last on the agreeing rows: {sp[good].max():.0f}/{sp[good].min():.0f}/{sp[good][-1]:.0f}")
