"""Minimal per-minute inputs for ivconf when the harness has no ctx["M"] for a session that DOES have the broker's
minute history (the recorded window: s44_wxfeat.one() skips sessions without a 1-second future file, so arena's M is
None there). Same formulas as s44_wxfeat (f_mom15, f_mom30, o_iv, o_iv15), read from bars closed by the decision
second 60*m + 59. Returns None when the session has no minute history."""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from apex import fastlab as FL

_C = {}


def build(ctx):
    day = ctx["day"]
    if day in _C:
        return _C[day]
    import arena
    from s44_wxfeat import minute_grid
    wx = arena._wx(day)
    if wx is None:
        return None
    D = ctx["D"]
    fs = D["fs"]; fw = FL._ffill0(D["fwd"])
    mins = np.arange(5, 345); rows = mins * 60 + 59
    X = pd.DataFrame({"minute": mins, "i": rows})
    f = fs[rows]
    for L in (900, 1800):
        X[f"f_mom{L // 60}"] = f - fs[np.maximum(rows - L, 0)]
    ks = sorted({int(x.split(":")[1]) for x in wx.what.unique() if x.startswith("opt:")})
    C = {k: minute_grid(wx, f"opt:{k}:call") for k in ks}; P = {k: minute_grid(wx, f"opt:{k}:put") for k in ks}
    CV = {k: minute_grid(wx, f"opt:{k}:call", "volume") for k in ks}; PV = {k: minute_grid(wx, f"opt:{k}:put", "volume") for k in ks}
    T = D["T"][rows]; fm = fw[rows]
    ivs = []; vol = []
    for n, m in enumerate(mins):
        F = fm[n]
        if not ks or not np.isfinite(F):
            ivs.append(np.nan); vol.append(np.nan); continue
        atm = min(ks, key=lambda k: abs(k - F))
        near = [k for k in ks if abs(k - atm) <= 150]
        vol.append(sum(np.nansum(CV[k][max(0, m - 4):m + 1]) + np.nansum(PV[k][max(0, m - 4):m + 1]) for k in near))
        st = C[atm][m] + P[atm][m]
        ivs.append(100 * st / (0.7979 * F * np.sqrt(T[n])) if np.isfinite(st) else np.nan)
    X["o_iv"] = ivs
    X["o_iv15"] = X.o_iv - X.o_iv.shift(15)
    vv = pd.Series(vol); X["o_vol_pace"] = vv / vv.expanding(10).mean()
    while len(_C) >= 4:
        _C.pop(next(iter(_C)))
    _C[day] = X
    return X
