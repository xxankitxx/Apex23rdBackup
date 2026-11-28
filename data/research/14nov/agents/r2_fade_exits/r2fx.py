"""r2_fade_exits: exit ladders built for REVERSION trades (round 2, 14 Nov 2026).

State exits the fixed ladder keys cannot express, passed to fastlab.exit_ladder's `extra` argument through the
harness's own hook: arena.run_day calls fam.stall(*exits["stall"]) and hands the result to exit_ladder. Importing this
module wraps fam.stall IN THIS PROCESS ONLY (fam.py is not edited): a tuple whose first item is a string is routed to
one of the rules below, anything else goes to the original fam.stall. The P&L is still arena.run_day's.

Every rule reads rows <= the second it decides on (the decision at hold offset k uses rows <= a + k, a = entry row):
  mr(w, minhold)        forward back at its rolling w-second mean (mean recomputed causally every second)
  mf(w, r, minhold)     forward has retraced r of the way to the w-second mean frozen at the decision second
  vw(minhold)           forward back at the session VWAP (captured future's VWAP at the last completed minute;
                        a per-second TWAP since 09:15 when the session has no captured data)
  vel(w, arm, out)      fitted w-second velocity (OLS slope of the forward, in 15-minute one-sigma units) has
                        turned in the trade's favour by `arm` and then fallen back to `out` (the reversion stalled)
  iv(lag, dmin)         the held contract's REAL implied vol (last completed minute) is back at its level `lag`
                        seconds before the decision, when the stretch moved it by at least dmin
  st(after, pk, band)   the original fam.stall
  cmb(spec, spec, ...)  the earliest of several rules
Carry-aware clocks (hold caps) come from calculus/s10_costs.py: non-delta carry of an at-the-money buyer is about
1.6 %/hr at dte 3+, 2.8 %/hr at dte 2, 4.8 %/hr at dte 1, 27 %/hr on expiry day, and about half 10:00-13:30."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (r"D:\ApexOptions", r"D:\ApexOptions\data\research\14nov\work"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np, pandas as pd
from apex import fastlab as FL
import fam

NO = 999.0                       # a forward trail no session reaches = no trail
N = FL.N
HALF = 0.0011
_DAY = {}                        # day -> per-second arrays (rows <= i only at use)
_IVC = {}                        # (day, K, side) -> held contract's IV at each minute end


# ── per-day causal arrays ───────────────────────────────────────────────────────────────────────────────────────────
def _fill(x):
    x = FL._ffill0(np.asarray(x, float))
    ok = np.isfinite(x)
    if ok.any() and not ok[0]:
        x[:np.argmax(ok)] = x[np.argmax(ok)]
    return x


def _rmean(x, w):
    c = np.cumsum(x); o = np.empty_like(x)
    o[:w] = c[:w] / np.arange(1, w + 1)
    o[w:] = (c[w:] - c[:-w]) / w
    return o


def _rslope(y, w):
    """OLS slope of y over rows r-w+1 .. r (points per second), causal; NaN for r < w-1."""
    n = len(y); t = np.arange(n, dtype=float)
    cy = np.cumsum(y); cty = np.cumsum(t * y)
    o = np.full(n, np.nan)
    r = np.arange(w - 1, n)
    sy = cy[r] - np.concatenate([[0.0], cy])[r - w + 1]
    sty = cty[r] - np.concatenate([[0.0], cty])[r - w + 1]
    # local time u = t - (r-w+1) in 0..w-1
    st = (w - 1) * w / 2.0; stt = (w - 1) * w * (2 * w - 1) / 6.0
    t0 = (r - w + 1).astype(float)
    suy = sty - t0 * sy
    o[r] = (w * suy - st * sy) / (w * stt - st * st)
    return o


def prep(ctx):
    """cache the session's causal arrays; generators call it before returning their signals."""
    day = ctx["day"]
    if day in _DAY:
        return _DAY[day]
    while len(_DAY) >= 6:
        _DAY.pop(next(iter(_DAY)))
    D = ctx["D"]
    fs = _fill(D["fs"])
    A = dict(fs=fs)
    for w in (600, 1200, 1800):
        A[f"m{w}"] = _rmean(fs, w)
    for w in (300, 600):
        A[f"v{w}"] = _rslope(fs, w)
    A["em15"] = fs * float(D["iv"]) * np.sqrt(900.0 / FL.YEAR_S)
    vw = np.cumsum(fs) / np.arange(1, len(fs) + 1)          # TWAP fallback
    M = ctx.get("M")
    if M is not None and len(M) and "f_vwap_d" in M:
        ii = M["i"].to_numpy().astype(int); vd = M["f_vwap_d"].to_numpy(float)
        ok = np.isfinite(vd) & (ii < len(fs))
        if ok.sum() > 10:
            lev = np.full(len(fs), np.nan)
            lev[ii[ok]] = fs[ii[ok]] - vd[ok]
            lev = FL._ffill0(lev)
            vw = np.where(np.isfinite(lev), lev, vw)
            A["vw_real"] = True
    A["vw"] = vw
    _DAY[day] = A
    return A


# ── state exits ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _A(c):
    return _DAY.get(c["D"]["day"])


def _rows(c):
    return c["a"] + np.arange(c["L"])


def mr(w=1200, minhold=60):
    def f(c):
        A = _A(c)
        if A is None:
            return None
        i, sg = c["i"], c["sg"]; r = _rows(c); m = A[f"m{w}"]
        if sg * (A["fs"][i] - m[i]) >= 0:                    # not stretched against the trade: no mean exit
            return None
        k = np.arange(c["L"])
        return (f"MR{w}", (k >= minhold) & (sg * (A["fs"][r] - m[r]) >= 0))
    return f


def mf(w=1200, rr=1.0, minhold=60):
    def f(c):
        A = _A(c)
        if A is None:
            return None
        i, sg = c["i"], c["sg"]; r = _rows(c)
        f0 = A["fs"][i]; tgt = f0 + rr * (A[f"m{w}"][i] - f0)
        if sg * (tgt - f0) <= 0:
            return None
        k = np.arange(c["L"])
        return (f"MF{w}", (k >= minhold) & (sg * (A["fs"][r] - tgt) >= 0))
    return f


def vw(minhold=60):
    def f(c):
        A = _A(c)
        if A is None:
            return None
        i, sg = c["i"], c["sg"]; r = _rows(c)
        if sg * (A["fs"][i] - A["vw"][i]) >= 0:
            return None
        k = np.arange(c["L"])
        return ("VWAP", (k >= minhold) & (sg * (A["fs"][r] - A["vw"][r]) >= 0))
    return f


def vel(w=300, arm=0.3, out=0.0, minhold=30):
    def f(c):
        A = _A(c)
        if A is None:
            return None
        i, sg = c["i"], c["sg"]; r = _rows(c)
        e15 = A["em15"][i]
        if not (e15 == e15 and e15 > 0):
            return None
        v = sg * A[f"v{w}"][r] * 900.0 / e15
        v = np.where(np.isfinite(v), v, 0.0)
        armed = np.maximum.accumulate(v >= arm)
        k = np.arange(c["L"])
        return (f"VEL{w}", (k >= minhold) & armed & (v <= out))
    return f


def _iv_minutes(c):
    D = c["D"]; j, cc = c["j"], c["c"]
    K = float(D["K"][j]); key = (D["day"], K, cc)
    if key not in _IVC:
        if len(_IVC) > 64:
            _IVC.clear()
        ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
        px = D["opt"][ends, j, cc, 0].astype(float) / (1 - HALF)
        fw = FL._ffill0(D["fwd"])
        with np.errstate(all="ignore"):
            iv = FL.iv_of(fw[ends], K, D["T"][ends], px, cc == 0)
        _IVC[key] = pd.Series(iv).ffill().to_numpy()
    return _IVC[key]


def iv(lag=1200, dmin=0.003, minhold=60):
    def f(c):
        ivm = _iv_minutes(c)
        i = c["i"]; r = _rows(c)
        mi = lambda s: np.clip((np.asarray(s) - 59) // 60, 0, 374).astype(int)      # last completed minute end <= s
        if i - lag < 59:
            return None
        pre, now = ivm[mi(i - lag)], ivm[mi(i)]
        if not (pre == pre and now == now) or abs(now - pre) < dmin:
            return None
        cur = ivm[mi(r)]
        k = np.arange(c["L"])
        return ("IVREV", (k >= minhold) & np.isfinite(cur) & ((cur - pre) * np.sign(now - pre) <= 0))
    return f


def st(after=900, pk=0.08, band=0.04):
    return fam._r2_orig_stall(after, pk, band)


def cmb(*specs):
    fs_ = [STATE[s[0]](*s[1:]) for s in specs]

    def f(c):
        best, out = None, None
        for g in fs_:
            x = g(c)
            if x is None:
                continue
            w = np.flatnonzero(x[1])
            if len(w) and (best is None or w[0] < best):
                best, out = w[0], x
        return out
    return f


STATE = dict(mr=mr, mf=mf, vw=vw, vel=vel, iv=iv, st=st, cmb=cmb)

if not hasattr(fam, "_r2_orig_stall"):
    fam._r2_orig_stall = fam.stall

    def _dispatch(*a):
        if a and isinstance(a[0], str):
            return STATE[a[0]](*a[1:])
        return fam._r2_orig_stall(*a)

    fam.stall = _dispatch


# ── carry-aware clocks ──────────────────────────────────────────────────────────────────────────────────────────────
def carry_rate(dte, minute):
    """non-delta carry of an at-the-money buyer, % of premium per hour (calculus/s10_costs.py medians)."""
    base = 27.0 if dte <= 0 else (4.8 if dte == 1 else (2.8 if dte == 2 else 1.6))
    return base * (0.5 if 45 <= minute < 255 else 1.0)


def carry_hold(dte, minute, budget, lo=300, hi=2700):
    """the clock that spends at most `budget` % of premium on carry (lo..hi seconds)."""
    return int(np.clip(3600.0 * budget / carry_rate(dte, minute), lo, hi))
