"""r2_iv_clock_greeks helpers.

real_iv(D, K, side)        the per-second IV the harness prices contract (K, side) with (same code as arena.realiv_series)
atm_iv_minutes(ctx)        real ATM IV per minute 0..374 (OTM put at the strike below F, OTM call above, interpolated
                           at F), from minute closes <= that minute's last second; NaN where unavailable
decompose(D, t)            a harness trade's result split into delta, gamma, theta, vega and spread parts (% of entry)
clock(dte, m)              the FOUND-fitted IV clock: mean ln(ATM IV at minute m / ATM IV at minute 5), by dte bucket
"""
import sys, os, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
from apex import fastlab as FL

N = FL.N
HERE = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"
_IVC = {}


def real_iv(D, K, side):
    import arena
    from s44_wxfeat import minute_grid
    key = (D["day"], int(K), side)
    if key in _IVC:
        return _IVC[key]
    while len(_IVC) > 200:
        _IVC.pop(next(iter(_IVC)))
    wx = arena._wx(D["day"])
    out = None
    if wx is not None:
        k = f"opt:{int(K)}:{'call' if side == 'CE' else 'put'}"
        if k in set(wx.what.unique()):
            c = minute_grid(wx, k)
            if np.isfinite(c).any():
                fw = FL._ffill0(D["fwd"])
                ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
                with np.errstate(all="ignore"):
                    ivm = FL.iv_of(fw[ends], float(K), D["T"][ends], c, side == "CE")
                ivm = pd.Series(ivm).ffill().bfill().to_numpy()
                if np.isfinite(ivm).any():
                    out = np.maximum(np.interp(np.arange(N), ends, ivm), 0.01)
    _IVC[key] = out
    return out


_ATM = {}


def atm_iv_minutes(ctx):
    """real ATM IV per minute (index 0..374), the value for minute m uses closes of minute m (known at 60m+59)."""
    day = ctx["day"]
    if day in _ATM:
        return _ATM[day]
    import arena
    from s44_wxfeat import minute_grid
    while len(_ATM) >= 6:
        _ATM.pop(next(iter(_ATM)))
    D = ctx["D"]; wx = arena._wx(day)
    out = np.full(375, np.nan)
    if wx is None:
        _ATM[day] = out
        return out
    fw = FL._ffill0(D["fwd"]); ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    F = fw[ends]; T = D["T"][ends]
    what = set(wx.what.unique())
    cache = {}

    def ivk(k, call):
        kk = (k, call)
        if kk not in cache:
            key = f"opt:{int(k)}:{'call' if call else 'put'}"
            if key not in what:
                cache[kk] = None
            else:
                c = minute_grid(wx, key)
                with np.errstate(all="ignore"):
                    v = FL.iv_of(F, float(k), T, c, call)
                v = np.asarray(v, float); v[(v <= 0.0105) | (v >= 5.9)] = np.nan
                cache[kk] = v
        return cache[kk]

    for m in range(375):
        if not (np.isfinite(F[m]) and T[m] > 0):
            continue
        klo = np.floor(F[m] / 50.0) * 50.0; khi = klo + 50.0
        a = None
        for call in (False, True):
            v = ivk(klo, call)
            if v is not None and np.isfinite(v[m]):
                a = v[m]; break
        b = None
        for call in (True, False):
            v = ivk(khi, call)
            if v is not None and np.isfinite(v[m]):
                b = v[m]; break
        w = (F[m] - klo) / 50.0
        if a is not None and b is not None:
            out[m] = (1 - w) * a + w * b
        elif a is not None:
            out[m] = a
        elif b is not None:
            out[m] = b
    _ATM[day] = out
    return out


def decompose(D, t):
    """delta / gamma / theta / vega / spread parts of a harness trade, % of the entry ask (they sum to t['ret'])."""
    K, side = float(t["K"]), t["side"]
    call = side == "CE"
    iv = real_iv(D, K, side)
    if iv is None:
        iv = np.full(N, float(D["iv"]))
    fw = FL._ffill0(D["fwd"])
    a, b = int(t["i_in"]), int(t["i_out"])
    F0, F1, T0, T1, s0, s1 = fw[a], fw[b], D["T"][a], max(D["T"][b], 1e-9), iv[a], iv[b]
    e, x = float(t["e"]), float(t["x"])
    pA = float(FL.b76(F0, K, T0, s0, call)); pB = float(FL.b76(F1, K, T0, s0, call))
    pC = float(FL.b76(F1, K, T1, s0, call)); pD = float(FL.b76(F1, K, T1, s1, call))
    d0, _, _ = FL.greeks(F0, K, T0, s0, call)
    dl = float(d0) * (F1 - F0)
    return dict(p_delta=100 * dl / e, p_gamma=100 * (pB - pA - dl) / e, p_theta=100 * (pC - pB) / e,
                p_vega=100 * (pD - pC) / e, p_spread=100 * ((x - pD) + (pA - e)) / e, dsig=s1 - s0, sig0=s0)


_CL = None


def clock():
    global _CL
    if _CL is None:
        _CL = json.load(open(os.path.join(HERE, "clock_found.json")))
    return _CL


def clock_at(dte, m):
    c = clock()["c"][str(min(int(dte), 4))]
    m = int(min(max(m, 5), 374))
    return c[m]
