"""r2_timing_vs_side finalist F3 - the same WHEN as F1 (er20 >= 0.25, every minute the state holds) with the
all-season side rule instead: fade the 20-minute move (buy the PE after a rise, the CE after a fall). Normal days only
(on found expiry days the fade side lost at this timing). The control that separates the timing from the IV side."""
import sys
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import numpy as np


def signals(ctx):
    if ctx["D"]["dte0"]:
        return []
    rows = np.arange(5, 345) * 60 + 59
    er = ctx["X"]["er1200"][rows]; m20 = ctx["X"]["mom1200"][rows]
    with np.errstate(invalid="ignore"):
        on = (er >= 0.25) & np.isfinite(m20) & (m20 != 0)
    return [(int(rows[k]), "PE" if m20[k] > 0 else "CE", "tvs_f20") for k in np.flatnonzero(on)]
