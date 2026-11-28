"""calculus 03: conditional forward moves of the kinematic states, on three independent sets (B1 = Nov 2022-Nov 2023,
B2 = Nov 2023-Nov 2024 1-minute bars; A = the found split per-second). Day-clustered t (mean of per-day means)."""
import sys, numpy as np, pandas as pd
pd.set_option("display.width", 250)
A = pd.read_parquet("events_A.parquet"); B = pd.read_parquet("events_B.parquet")
B1 = B[B.day < "2023-11-15"]; B2 = B[B.day >= "2023-11-15"]
SETS = {"B1": B1, "B2": B2, "A": A}

def cond_stat(E, mask, sign, H):
    y = (E[f"y{H}"] * sign)[mask]
    g = y.groupby(E.day[mask]).mean().dropna()
    if len(g) < 5: return (np.nan, np.nan, len(y))
    return (round(100 * g.mean(), 2), round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 2), int(mask.sum()))

def row(name, fn, H=30, normal_only=True):
    out = [name]
    for k, E in SETS.items():
        E = E[(E.dte > 0)] if normal_only else E
        E = E[(E.m >= 15) & (E.m <= 330)]
        mask, sign = fn(E)
        out.append(cond_stat(E, mask.fillna(False).to_numpy() if hasattr(mask, 'fillna') else mask, sign, H))
    return out

rows = []
for W in (5, 10, 20, 40):
    for v0 in (1.0, 2.0, 3.0):
        v, a = f"v{W}", f"a{W}"
        rows.append(row(f"acc  W{W} |v|>={v0} v*a>0 follow", lambda E: ((E[v].abs() >= v0) & (E[v] * E[a] > 0), np.sign(E[v]))))
        rows.append(row(f"dec  W{W} |v|>={v0} v*a<0 follow", lambda E: ((E[v].abs() >= v0) & (E[v] * E[a] < 0), np.sign(E[v]))))
for L in (10, 20, 30, 60):
    for z in (0.2, 0.3, 0.45, 0.6):
        d = f"d{L}"
        rows.append(row(f"disp d{L}>={z} follow", lambda E: (E[d].abs() >= z, np.sign(E[d]))))
for z in (0.3, 0.45):
    for W in (5, 10):
        v, a = f"v{W}", f"a{W}"
        rows.append(row(f"stretch d20>={z} & W{W} still-acc follow", lambda E: ((E.d20.abs() >= z) & (np.sign(E[v]) == np.sign(E.d20)) & (np.sign(E[a]) == np.sign(E.d20)), np.sign(E.d20))))
        rows.append(row(f"stretch d20>={z} & W{W} braking follow", lambda E: ((E.d20.abs() >= z) & (np.sign(E[v]) == np.sign(E.d20)) & (np.sign(E[a]) != np.sign(E.d20)), np.sign(E.d20))))
        rows.append(row(f"stretch d20>={z} & W{W} turned follow", lambda E: ((E.d20.abs() >= z) & (np.sign(E[v]) != np.sign(E.d20)), np.sign(E.d20))))
for k0 in (5, 10, 20):
    for W in (10, 20):
        rows.append(row(f"ke{W}>={k0} follow v", lambda E: (E[f"ke{W}"] >= k0, np.sign(E[f"v{W}"]))))
for x0 in (0.1, 0.2, 0.3):
    rows.append(row(f"x30>={x0} follow", lambda E: (E.x30.abs() >= x0, np.sign(E.x30))))
for p0 in (0.2, 0.4, 0.8):
    rows.append(row(f"proj pv>={p0} pa same follow", lambda E: ((E.pv.abs() >= p0) & (np.sign(E.pa) == np.sign(E.pv)) & (E.m >= 60), np.sign(E.pv))))
    rows.append(row(f"proj pv>={p0} pa opp follow", lambda E: ((E.pv.abs() >= p0) & (np.sign(E.pa) != np.sign(E.pv)) & (E.m >= 60), np.sign(E.pv))))
for H in (15, 60):
    pass
T = pd.DataFrame(rows, columns=["state(+ = continues)", "B1 (mean%sig, t, n)", "B2", "A found"])
print(T.to_string(index=False))
T.to_csv("study_H30.csv", index=False)
