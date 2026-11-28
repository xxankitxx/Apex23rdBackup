"""calculus 07: the unbiased (pooled, day-clustered) kinematic tables by time of day and by days-to-expiry, to see
whether persistence or reversion is reliable in any part of the session on all three sets (B1, B2, A)."""
import numpy as np, pandas as pd
exec(open("s06_pooled.py").read().split('print("follow sign')[0])
BK = ((15, 45), (45, 105), (105, 195), (195, 255), (255, 315))
for col, z in (("v10", 2.0), ("v40", 2.0), ("d20", 0.3), ("d60", 0.45), ("x30", 0.2), ("x120", 0.3), ("dopen", 0.5)):
    for H in (15, 30):
        for lo, hi in BK:
            tabm(f"{col}>={z} H{H} m{lo}-{hi}", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=H, mlo=lo, mhi=hi)
    print()
print("by days to expiry (H30, all minutes 15-330)")
for col, z in (("v40", 2.0), ("d20", 0.3), ("x30", 0.2), ("dopen", 0.5)):
    for lo, hi in ((1, 1), (2, 2), (3, 9)):
        tabm(f"{col}>={z} dte{lo}-{hi}", lambda E: ((E[col].abs() >= z) & (E.dte >= lo) & (E.dte <= hi), np.sign(E[col])))
