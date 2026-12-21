import rk
from rk import cond, mk, test
R = 1
# round 1: other books' finished SAME-side trades have been winning too often lately -> alpha is late
for fams in ("LPNOF", "L", "LP", "LN", "LPN"):
    for w in (30, 60):
        for thr in (0.6, 0.64, 0.67, 0.7, 0.75):
            test(f"r1 wr{w}_all_s>={thr} {fams}", mk(cond(f"wr{w}_all_s", ">=", thr, (f"n{w}_all_s", 10)), fams), R, quiet=False)
