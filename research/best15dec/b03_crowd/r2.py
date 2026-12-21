import os
from rk import cond, mk, test
R = 2; part = os.environ["PART"]
if part == "a":      # window neighbours at 0.67, Leader + Breakout and all books
    for fams in ("LN", "LPNOF"):
        for w in (40, 45, 50, 55, 65, 70, 75, 90, 120, 999):
            test(f"r2 wr{w}_all_s>=0.67 {fams}", mk(cond(f"wr{w}_all_s", ">=", 0.67, (f"n{w}_all_s", 10)), fams), R)
if part == "b":      # finer lines at 60 min
    for fams in ("LN",):
        for thr in (0.62, 0.63, 0.65, 0.66, 0.68, 0.69, 0.72):
            test(f"r2 wr60_all_s>={thr} {fams}", mk(cond("wr60_all_s", ">=", thr, ("n60_all_s", 10)), fams), R)
    for mn in (0, 20, 40, 60):
        test(f"r2 wr60_all_s>=0.67 LN min{mn}", mk(cond("wr60_all_s", ">=", 0.67, ("n60_all_s", mn)), "LN"), R)
    for fams in ("N", "P", "O", "LO", "LNO", "LNF"):
        test(f"r2 wr60_all_s>=0.67 {fams}", mk(cond("wr60_all_s", ">=", 0.67, ("n60_all_s", 10)), fams), R)
