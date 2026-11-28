"""calculus 05: when inside a stretch does the spring pay? run length, the day's displacement from the open, and
re-arming entries (a trade whenever stretched and flat), on B1 / B2 / A (normal days)."""
import numpy as np, pandas as pd
exec(open("s04_spring.py").read().split('print("fade = minus')[0])
def runlen(E, mask):
    g = (~mask).groupby(E.day).cumsum()
    return mask.groupby([E.day, g]).cumsum()
def tabm(title, fn, H=30):
    out = [title]
    for k, E in SETS.items():
        E = E[(E.dte > 0) & (E.m >= 15) & (E.m <= 330)].reset_index(drop=True)
        mask, sign = fn(E)
        out.append(st(E, mask.fillna(False).astype(bool), sign, H))
    print(f"{out[0]:52s} | " + " | ".join(out[1:]))
for z in (0.2, 0.3):
    for k in (1, 3, 5, 10, 20):
        tabm(f"x30>={z} run hits {k} min (one event)", lambda E: ((runlen(E, E.x30.abs() >= z) == k), np.sign(E.x30)))
print()
for z in (0.15, 0.2, 0.3):
    for o in (0.3, 0.5, 0.8):
        tabm(f"FIRST x30>={z} & dopen>={o} same", lambda E: (first_cross(E, (E.x30.abs() >= z) & (E.dopen.abs() >= o) & (np.sign(E.dopen) == np.sign(E.x30))), np.sign(E.x30)))
print()
for o in (0.5, 0.8, 1.0):
    tabm(f"FIRST dopen>={o} (day stretch from open)", lambda E: (first_cross(E, E.dopen.abs() >= o), np.sign(E.dopen)))
    tabm(f"ALL dopen>={o}", lambda E: (E.dopen.abs() >= o, np.sign(E.dopen)))
print()
# events every 15 minutes while stretched (a re-arming account would trade about this often)
for z in (0.2, 0.3):
    tabm(f"x30>={z} sampled every 15 min", lambda E: ((E.x30.abs() >= z) & (E.m % 15 == 0), np.sign(E.x30)))
    tabm(f"x60>={z} sampled every 15 min", lambda E: ((E.x60.abs() >= z) & (E.m % 15 == 0), np.sign(E.x60)))
    tabm(f"x120>={z+0.1} sampled every 15 min", lambda E: ((E.x120.abs() >= z + 0.1) & (E.m % 15 == 0), np.sign(E.x120)))
