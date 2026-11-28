"""s15: c20_9y's own trades split by the day's efficiency so far (w_er_day) at the trigger, expiry and normal days
apart, with a within-day permutation test of the difference in mean result (labels shuffled inside each day).
This is the property behind the c20_9e near-miss; it was looked at AFTER the 240-condition screen pointed to it."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
df = lab.trades()
rng = np.random.default_rng(3)
for book in ("c20_9y", "c20_9x", "conductor"):
    for exp in (True, False):
        y = df[(df.book == book) & (df.expiry_day == exp) & df.w_er_day.notna()].copy()
        y["peak_pct"] = 100 * y.peak_pts / y.entry
        for thr in (0.05, 0.08, 0.12):
            hi = (y.w_er_day >= thr).values
            if hi.sum() < 3 or (~hi).sum() < 3:
                continue
            r = y.ret_pct.values
            obs = r[~hi].mean() - r[hi].mean()
            idx = [np.where(y.day.values == d)[0] for d in y.day.unique()]
            hits, NP = 0, 5000
            for _ in range(NP):
                sh = hi.copy()
                for ix in idx:
                    sh[ix] = hi[rng.permutation(ix)]
                hits += (r[~sh].mean() - r[sh].mean()) >= obs - 1e-12
            days_lo_better = 0
            days_both = 0
            for d in y.day.unique():
                m = y.day.values == d
                if (hi & m).sum() and (~hi & m).sum():
                    days_both += 1
                    days_lo_better += r[~hi & m].mean() > r[hi & m].mean()
            print(f"{book:10s} {'expiry' if exp else 'normal'} er_day cut {thr:.2f}: below n {int((~hi).sum()):3d} mean {r[~hi].mean():+6.2f} sum {r[~hi].sum():+7.1f} "
                  f"winners {int((r[~hi] > 0).sum()):2d} | at or above n {int(hi.sum()):3d} mean {r[hi].mean():+6.2f} sum {r[hi].sum():+7.1f} winners {int((r[hi] > 0).sum()):2d} | "
                  f"days with both sides {days_both}, 'below' better on {days_lo_better} | within-day p (one-sided) {hits / NP:.3f}")
    print()
print("tests in this script: up to 18")
