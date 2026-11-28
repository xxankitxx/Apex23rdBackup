"""s00: what is in a fastlab day, how long a load takes, the day's shape (range, efficiency) for the 12 fast days."""
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
from apex import fastlab as FL  # noqa: E402

days = lab.fast_days()
print("fast days:", days)
for day in days:
    assert day not in lab.SEALED
    t0 = time.time()
    D = FL.load_day(day)
    t1 = time.time()
    fs = D["fs"]
    sp = D["sis"][:, 2].astype(float)
    fv = D["fvol"]
    ok = np.isfinite(fs)
    first = fs[ok][0]
    hi, lo = np.nanmax(fs), np.nanmin(fs)
    last = fs[ok][-1]
    i10, i1430 = FL.row_of("10:00"), FL.row_of("14:30")
    seg = fs[i10:i1430]
    d60 = np.abs(np.diff(seg[::60]))
    er = abs(seg[-1] - seg[0]) / np.nansum(d60)
    print(f"{day} exp={D['dte0']!s:5} load {t1 - t0:4.1f}s K {len(D['K'])} fwd nan {100 * (~ok).mean():4.1f}% spot nan "
          f"{100 * (~np.isfinite(sp)).mean():4.1f}% fvol nan {100 * (~np.isfinite(fv)).mean():4.1f}%  open {first:.0f} "
          f"hi {hi:.0f} lo {lo:.0f} close {last:.0f} range {hi - lo:.0f}  10:00-14:30 net {seg[-1] - seg[0]:+.0f} "
          f"er {er:.2f} range {np.nanmax(seg) - np.nanmin(seg):.0f} black {100 * D['black'].mean():.1f}% "
          f"basis fwd-spot {np.nanmedian(fs - sp):+.1f}")
t0 = time.time()
L = FL.live_day(D)
print("live_day", round(time.time() - t0, 1), "s")
