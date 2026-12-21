import os
from rk import cond, mk, test
part = os.environ["PART"]
if part == "a":   # round 3: books standing on the OPPOSITE side right now (a warning)
    R = 3
    for fams in ("LPNOF", "L", "LN"):
        for k, thrs in (("in_sis_o", (1, 2)), ("in_t28_o", (1, 2, 3)), ("in_all_o", (6, 8, 10))):
            for thr in thrs:
                test(f"r3 {k}>={thr} {fams}", mk(cond(k, ">=", thr), fams), R)
    for thr in (-2, 0, 1):
        test(f"r3 net_all<={thr} LPNOF", mk(cond("net_all", "<=", thr), "LPNOF"), R)
if part == "b":   # round 4: per-book readings from the table
    R = 4
    for thr in (18, 20, 22, 24, 26):
        test(f"r4 l15_all_s>={thr} P", mk(cond("l15_all_s", ">=", thr), "P"), R)
    for thr in (3.0, 4.0, 5.3, 6.5):
        test(f"r4 avg15_t28_s>={thr} P", mk(cond("avg15_t28_s", ">=", thr, ("n15_t28_s", 3)), "P"), R)
    for k, thrs in (("avg60_fade_s", (-1.0, -0.165, 0.5, 1.0)), ("wr60_fade_s", (0.43, 0.5, 0.6)), ("wr999_fade_s", (0.55, 0.636, 0.7))):
        for thr in thrs:
            test(f"r4 {k}>={thr} N", mk(cond(k, ">=", thr, (k.replace("avg", "n").replace("wr", "n"), 2)), "N"), R)
    for thr in (4, 5, 6):
        test(f"r4 l15_fc_s>={thr} LPNOF", mk(cond("l15_fc_s", ">=", thr), "LPNOF"), R)
