"""calculus 04: the spring (distance from a moving equilibrium) on three independent sets; all minutes and first
crossings; by horizon, equilibrium time constant, threshold, time of day, expiry vs normal."""
import numpy as np, pandas as pd
pd.set_option("display.width", 250)
A = pd.read_parquet("events_A.parquet"); B = pd.read_parquet("events_B.parquet")
SETS = {"B1": B[B.day < "2023-11-15"], "B2": B[B.day >= "2023-11-15"], "A": A}

def st(E, mask, sign, H):
    y = (E[f"y{H}"] * sign)[mask]
    g = y.groupby(E.day[mask]).mean().dropna()
    if len(g) < 5: return "   n<5"
    return f"{100*g.mean():6.2f} ({g.mean()/(g.std(ddof=1)/np.sqrt(len(g))):5.2f}) n{int(mask.sum()):5d}"

def first_cross(E, mask):
    prev = mask.groupby(E.day).shift(1).fillna(False).astype(bool)
    return mask & ~prev

def tab(title, fn, H=30, expiry=False, first=False, mlo=15, mhi=330):
    out = [title]
    for k, E in SETS.items():
        E = E[(E.dte == 0) if expiry else (E.dte > 0)]
        E = E[(E.m >= mlo) & (E.m <= mhi)].reset_index(drop=True)
        mask, sign = fn(E)
        mask = mask.fillna(False).astype(bool)
        if first: mask = first_cross(E, mask)
        out.append(st(E, mask, sign, H))
    print(f"{out[0]:46s} | " + " | ".join(out[1:]))

print("fade = minus 'follow': negative numbers mean the stretch reverts (fade wins). mean %sigma (t) n")
for col in ("x10", "x30", "x60", "x120", "xr30", "xr60"):
    thr = (0.1, 0.15, 0.2, 0.3) if col in ("x10",) else ((0.15, 0.2, 0.3, 0.4) if col[1] != "r" else (1.5, 2.0, 3.0, 4.0))
    for z in thr:
        tab(f"{col}>={z} follow H30", lambda E: (E[col].abs() >= z, np.sign(E[col])))
print("\nfirst crossings, H30 and H60")
for col, z in (("x30", 0.2), ("x30", 0.25), ("x30", 0.3), ("x60", 0.3), ("x10", 0.15), ("xr30", 2.0), ("xr30", 3.0)):
    tab(f"FIRST {col}>={z} H30", lambda E: (E[col].abs() >= z, np.sign(E[col])), first=True)
    tab(f"FIRST {col}>={z} H60", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=60, first=True)
    tab(f"FIRST {col}>={z} H15", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=15, first=True)
print("\nx30>=0.2 by time of day (H30)")
for lo, hi in ((15, 45), (45, 105), (105, 195), (195, 255), (255, 330)):
    tab(f"x30>=0.2 m{lo}-{hi}", lambda E: (E.x30.abs() >= 0.2, np.sign(E.x30)), mlo=lo, mhi=hi)
print("\nexpiry days")
for col, z in (("x30", 0.2), ("x30", 0.3), ("x10", 0.15), ("xr30", 2.0)):
    tab(f"EXP {col}>={z} H30", lambda E: (E[col].abs() >= z, np.sign(E[col])), expiry=True)
    tab(f"EXP {col}>={z} H15", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=15, expiry=True)
print("\nx30>=0.2 split by kinematic state at entry (W10): still accelerating / braking / turned (H30)")
for nm, f in (("acc", lambda E: (np.sign(E.v10) == np.sign(E.x30)) & (np.sign(E.a10) == np.sign(E.x30))),
              ("brake", lambda E: (np.sign(E.v10) == np.sign(E.x30)) & (np.sign(E.a10) != np.sign(E.x30))),
              ("turned", lambda E: (np.sign(E.v10) != np.sign(E.x30)))):
    tab(f"x30>=0.2 & {nm}", lambda E: ((E.x30.abs() >= 0.2) & f(E), np.sign(E.x30)))
print("\nx30>=0.2 with the 60/120-min trend agreeing or not (is the stretch with or against the bigger trend?)")
tab("x30>=0.2 & d60 same sign", lambda E: ((E.x30.abs() >= 0.2) & (np.sign(E.d60) == np.sign(E.x30)) , np.sign(E.x30)))
tab("x30>=0.2 & d60 opp sign", lambda E: ((E.x30.abs() >= 0.2) & (np.sign(E.d60) != np.sign(E.x30)) , np.sign(E.x30)))
tab("x30>=0.2 & x120 same & |x120|>=.3", lambda E: ((E.x30.abs() >= 0.2) & (np.sign(E.x120) == np.sign(E.x30)) & (E.x120.abs() >= 0.3), np.sign(E.x30)))
tab("x30>=0.2 & |dopen|<0.5", lambda E: ((E.x30.abs() >= 0.2) & (E.dopen.abs() < 0.5), np.sign(E.x30)))
tab("x30>=0.2 & |dopen|>=0.5 same", lambda E: ((E.x30.abs() >= 0.2) & (E.dopen.abs() >= 0.5) & (np.sign(E.dopen) == np.sign(E.x30)), np.sign(E.x30)))
print("\noption-like: favourable excursion minus adverse within H30 for the fade, x30>=0.2 first crossing")
for k, E in SETS.items():
    E = E[(E.dte > 0) & (E.m >= 15) & (E.m <= 330)].reset_index(drop=True)
    m = first_cross(E, E.x30.abs() >= 0.2)
    s = -np.sign(E.x30)
    fav = np.where(s > 0, E.up30, E.dn30)[m]; adv = np.where(s > 0, E.dn30, E.up30)[m]
    print(k, "n", m.sum(), "median fav", round(100*np.nanmedian(fav),1), "median adv", round(100*np.nanmedian(adv),1), "P(fav>0.1)", round(np.nanmean(fav > 0.1),2), "P(adv>0.1)", round(np.nanmean(adv>0.1),2))
