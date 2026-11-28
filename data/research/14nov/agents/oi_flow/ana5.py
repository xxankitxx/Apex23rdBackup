"""incremental information check: OLS of (y_CE - y_PE) and of each side on standardised OI features plus price
controls, standard errors clustered by day (rows overlap within a day). Found split only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim
T = sim.table()
for c in ("cwd", "pwd", "mpd", "x_mom900", "x_mom1200", "x_mom3600"):
    T[c + "_z"] = T[c] / T.em
T["tod"] = T.minute / 345.0
OI = ["nf5", "nf15", "ca15", "pb15", "cu15", "pu15", "dcw15", "dpw15", "dcw5", "dpw5", "tf15", "tf30", "dpcr15", "dpcr_d", "pcr", "pos", "mpd_z", "dkc30", "dkp30", "cws", "pws", "cwd_z", "pwd_z"]
CTL = ["x_mom900_z", "x_mom1200_z", "x_mom3600_z", "tod"]


def ols_cl(y, X, g):
    X = np.column_stack([np.ones(len(X)), X])
    XtX = np.linalg.pinv(X.T @ X)
    b = XtX @ X.T @ y
    e = y - X @ b
    S = np.zeros((X.shape[1], X.shape[1]))
    for gg in np.unique(g):
        k = g == gg
        u = X[k].T @ e[k]
        S += np.outer(u, u)
    V = XtX @ S @ XtX
    return b[1:], b[1:] / np.sqrt(np.diag(V)[1:])


for typ, g in (("normal", T[~T.exp]), ("expiry", T[T.exp])):
    cols = OI + CTL
    h = g.dropna(subset=cols + ["y_CE", "y_PE"])
    Z = (h[cols] - h[cols].mean()) / h[cols].std()
    Z = Z.clip(-4, 4).to_numpy()
    print(f"\n==== {typ} rows {len(h)} days {h.day.nunique()}  (t clustered by day; coef in % per 1 sd)")
    out = {}
    for nm, y in (("CE-PE", (h.y_CE - h.y_PE).to_numpy()), ("CE", h.y_CE.to_numpy()), ("PE", h.y_PE.to_numpy())):
        b, t = ols_cl(y, Z, h.day.to_numpy())
        out[nm + "_b"] = b; out[nm + "_t"] = t
    R = pd.DataFrame(out, index=cols).round(2)
    print(R.to_string())
    # single-feature (with controls) t for CE-PE, to avoid collinearity masking
    print("single OI feature + controls, CE-PE:")
    s = []
    for f in OI:
        cc = [f] + CTL
        Z1 = ((h[cc] - h[cc].mean()) / h[cc].std()).clip(-4, 4).to_numpy()
        b, t = ols_cl((h.y_CE - h.y_PE).to_numpy(), Z1, h.day.to_numpy())
        s.append((f, round(b[0], 2), round(t[0], 2)))
    print(" ".join(f"{a}:{b:+.2f}({c:+.1f})" for a, b, c in sorted(s, key=lambda r: -abs(r[2]))))
