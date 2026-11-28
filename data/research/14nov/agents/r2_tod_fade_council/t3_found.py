"""Second short round on FOUND (bank replay) on the pm_off base: reversion ladder for s10/orbL (frees the account
sooner, fewer champion trades displaced), the afternoon trend stream, hmm in place of s10, signal dedupe."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pandas as pd
import t1_found as T1

N1 = T1.endat(T1.NORM0, "13:00"); E1 = T1.endat(T1.EXP0, "13:00")
PM = [("s60f", "13:00", "14:30")]
tpN = T1.swap(T1.swap(N1, "s10", "s10tp"), "orbL", "orbLtp"); tpE = T1.swap(E1, "s10", "s10tp")
V = {
    "am_tp": (tpN, tpE, None),
    "am_tp_pm": (tpN + PM, tpE + PM, None),
    "am_hmm": (T1.swap(N1, "s10", "hmm"), T1.swap(E1, "s10", "hmm"), None),
    "am_dedupe10": (N1, E1, 600),
    "am_pm_expiry_only": (N1, E1 + PM, None),
}
out = []
for k, (n, e, dd) in V.items():
    R = T1.run(k, n, e, dd); T1.show(R); out.append(R)
pd.concat(out).to_csv(os.path.join(HERE, "t3_found.csv"), index=False)
