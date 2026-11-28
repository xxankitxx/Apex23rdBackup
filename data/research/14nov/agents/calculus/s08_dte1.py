"""calculus 08: the session before expiry (dte 1) and expiry day (dte 0) in detail: does motion persist there (a
short-gamma market), on all three sets? Unbiased pooled means, day-clustered t."""
import numpy as np, pandas as pd
exec(open("s06_pooled.py").read().split('print("follow sign')[0])
def tabd(title, fn, H=30, dte=1, mlo=15, mhi=330):
    out = [title]
    for k, E in SETS.items():
        E = E[(E.dte == dte) & (E.m >= mlo) & (E.m <= mhi)].reset_index(drop=True)
        mask, sign = fn(E)
        out.append(st(E, mask.fillna(False).astype(bool), sign, H))
    print(f"{out[0]:50s} | " + " | ".join(out[1:]), flush=True)
for dte in (1, 0):
    print(f"==== dte {dte}  (days: B1 %d, B2 %d, A %d)" % tuple(E[E.dte == dte].day.nunique() for E in SETS.values()))
    for H in (15, 30, 60):
        for col, z in (("v10", 1.0), ("v10", 2.0), ("v20", 2.0), ("v40", 1.0), ("v40", 2.0), ("v40", 3.0), ("d20", 0.2), ("d20", 0.3), ("d60", 0.3), ("d60", 0.5), ("x30", 0.15), ("x30", 0.25), ("dopen", 0.3), ("dopen", 0.5), ("dopen", 0.8), ("pv", 0.4)):
            tabd(f"d{dte} {col}>={z} H{H}", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=H, dte=dte)
        print()
    for col, z in (("v40", 2.0), ("dopen", 0.5)):
        tabd(f"d{dte} FIRST {col}>={z} H30", lambda E: (first_cross(E, E[col].abs() >= z), np.sign(E[col])), dte=dte)
        tabd(f"d{dte} FIRST {col}>={z} H60", lambda E: (first_cross(E, E[col].abs() >= z), np.sign(E[col])), H=60, dte=dte)
    tabd(f"d{dte} v40>=2 & a40 same H30", lambda E: ((E.v40.abs() >= 2) & (np.sign(E.a40) == np.sign(E.v40)), np.sign(E.v40)), dte=dte)
    tabd(f"d{dte} v40>=2 & v10 same H30", lambda E: ((E.v40.abs() >= 2) & (np.sign(E.v10) == np.sign(E.v40)), np.sign(E.v40)), dte=dte)
    tabd(f"d{dte} v40>=2 & v10 opp (pullback) H30", lambda E: ((E.v40.abs() >= 2) & (np.sign(E.v10) != np.sign(E.v40)), np.sign(E.v40)), dte=dte)
    tabd(f"d{dte} dopen>=.5 & v10 same H30", lambda E: ((E.dopen.abs() >= .5) & (np.sign(E.v10) == np.sign(E.dopen)), np.sign(E.dopen)), dte=dte)
    tabd(f"d{dte} dopen>=.5 & v10 opp H30", lambda E: ((E.dopen.abs() >= .5) & (np.sign(E.v10) != np.sign(E.dopen)), np.sign(E.dopen)), dte=dte)
    for lo, hi in ((15, 75), (75, 165), (165, 255), (255, 330)):
        tabd(f"d{dte} v40>=2 H30 m{lo}-{hi}", lambda E: (E.v40.abs() >= 2, np.sign(E.v40)), dte=dte, mlo=lo, mhi=hi)
        tabd(f"d{dte} dopen>=.5 H30 m{lo}-{hi}", lambda E: (E.dopen.abs() >= .5, np.sign(E.dopen)), dte=dte, mlo=lo, mhi=hi)
