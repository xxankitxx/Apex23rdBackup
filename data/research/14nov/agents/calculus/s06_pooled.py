"""calculus 06: the s03-s05 tables RE-DONE with an unbiased estimator. The mean of per-day means over a state that
holds for a path-dependent number of minutes is biased toward reversal (a day that crosses and falls back has few
minutes, all negative; equal day weights over-count it). Here: the pooled mean over events, with a day-clustered t
(sum of y / sqrt of the sum over days of the squared day sums)."""
import numpy as np, pandas as pd
A = pd.read_parquet("events_A.parquet"); B = pd.read_parquet("events_B.parquet")
SETS = {"B1": B[B.day < "2023-11-15"], "B2": B[B.day >= "2023-11-15"], "A": A}
def st(E, mask, sign, H):
    y = (E[f"y{H}"] * sign)[mask].dropna()
    if len(y) < 10: return "   n<10"
    s = y.groupby(E.day[y.index]).sum()
    t = y.sum() / np.sqrt((s ** 2).sum())
    return f"{100*y.mean():6.2f} ({t:5.2f}) n{len(y):5d}"
def first_cross(E, mask):
    prev = mask.groupby(E.day).shift(1).fillna(False).astype(bool)
    return mask & ~prev
def tabm(title, fn, H=30, expiry=False, mlo=15, mhi=330):
    out = [title]
    for k, E in SETS.items():
        E = E[((E.dte == 0) if expiry else (E.dte > 0)) & (E.m >= mlo) & (E.m <= mhi)].reset_index(drop=True)
        mask, sign = fn(E)
        out.append(st(E, mask.fillna(False).astype(bool), sign, H))
    print(f"{out[0]:50s} | " + " | ".join(out[1:]), flush=True)
print("follow sign: + continues, - reverts. pooled mean %sigma (clustered t) n")
for W in (5, 10, 20, 40):
    for v0 in (1.0, 2.0, 3.0):
        tabm(f"ALL v{W}>={v0} follow", lambda E: (E[f"v{W}"].abs() >= v0, np.sign(E[f"v{W}"])))
for W in (10, 40):
    for v0 in (2.0,):
        tabm(f"ALL v{W}>={v0} & accel same follow", lambda E: ((E[f"v{W}"].abs() >= v0) & (np.sign(E[f"a{W}"]) == np.sign(E[f"v{W}"])), np.sign(E[f"v{W}"])))
        tabm(f"ALL v{W}>={v0} & accel opp follow", lambda E: ((E[f"v{W}"].abs() >= v0) & (np.sign(E[f"a{W}"]) != np.sign(E[f"v{W}"])), np.sign(E[f"v{W}"])))
for W in (10, 40):
    for a0 in (1.0, 2.0):
        tabm(f"ALL a{W}>={a0} follow accel", lambda E: (E[f"a{W}"].abs() >= a0, np.sign(E[f"a{W}"])))
for L in (10, 20, 30, 60):
    for z in (0.2, 0.3, 0.45, 0.6):
        tabm(f"ALL d{L}>={z} follow", lambda E: (E[f"d{L}"].abs() >= z, np.sign(E[f"d{L}"])))
for col in ("x10", "x30", "x60", "x120"):
    for z in (0.15, 0.2, 0.3, 0.4):
        tabm(f"ALL {col}>={z} follow", lambda E: (E[col].abs() >= z, np.sign(E[col])))
        tabm(f"FIRST {col}>={z} follow", lambda E: (first_cross(E, E[col].abs() >= z), np.sign(E[col])))
for col in ("xr30", "xr60"):
    for z in (1.0, 1.5):
        tabm(f"ALL {col}>={z} follow", lambda E: (E[col].abs() >= z, np.sign(E[col])))
for k0 in (5, 10, 20):
    tabm(f"ALL ke20>={k0} follow v", lambda E: (E.ke20 >= k0, np.sign(E.v20)))
for o in (0.3, 0.5, 0.8, 1.0):
    tabm(f"ALL dopen>={o} follow", lambda E: (E.dopen.abs() >= o, np.sign(E.dopen)))
    tabm(f"FIRST dopen>={o} follow", lambda E: (first_cross(E, E.dopen.abs() >= o), np.sign(E.dopen)))
for p0 in (0.2, 0.4, 0.8):
    tabm(f"ALL proj pv>={p0} pa same follow", lambda E: ((E.pv.abs() >= p0) & (np.sign(E.pa) == np.sign(E.pv)) & (E.m >= 60), np.sign(E.pv)))
    tabm(f"ALL proj pv>={p0} pa opp follow", lambda E: ((E.pv.abs() >= p0) & (np.sign(E.pa) != np.sign(E.pv)) & (E.m >= 60), np.sign(E.pv)))
print("expiry days")
for col, z in (("v10", 2.0), ("v40", 2.0), ("d20", 0.3), ("x30", 0.2), ("dopen", 0.5)):
    tabm(f"EXP ALL {col}>={z} follow H15", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=15, expiry=True)
    tabm(f"EXP ALL {col}>={z} follow H30", lambda E: (E[col].abs() >= z, np.sign(E[col])), H=30, expiry=True)
