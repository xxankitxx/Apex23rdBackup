"""
Black-76 pricing on the forward, vectorised implied vol and Greeks (G4 §5.3).

* Forward = synthetic, from ATM put-call parity (F = K + C - P), with the
  futures price as fallback. Pricing on the forward removes spot/basis bias.
* IV by bisection on the premium (robust near expiry); invalid when the premium
  is at/below forward intrinsic (deep ITM) — delta then defaults to ±0.99.
* Time = calendar years to 15:30 IST on expiry; floor 600 s on expiry day.
  Theta is reported per TRADING minute (the session holds all intraday decay
  from the market's point of view: day theta / 375).
No scipy: the normal CDF uses an erf approximation (|error| < 1.5e-7).
"""
import math
from datetime import datetime

import numpy as np

from . import config

SQRT2 = math.sqrt(2.0)
INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)


def _erf(x):
    x = np.asarray(x, dtype=float)
    s = np.sign(x)
    a = np.abs(x)
    t = 1.0 / (1.0 + 0.3275911 * a)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t
               + 0.254829592) * t * np.exp(-a * a)
    return s * y


def ncdf(x):
    return 0.5 * (1.0 + _erf(np.asarray(x, dtype=float) / SQRT2))


def npdf(x):
    x = np.asarray(x, dtype=float)
    return INV_SQRT_2PI * np.exp(-0.5 * x * x)


def years_to_expiry(expiry_iso: str, now: datetime) -> float:
    exp = datetime.fromisoformat(expiry_iso).replace(hour=15, minute=30, tzinfo=config.IST)
    secs = (exp - now).total_seconds()
    floor = 600.0 if now.date().isoformat() == expiry_iso else 60.0
    return max(secs, floor) / (365.0 * 86400.0)


def b76_price(F, K, T, sig, is_call):
    F, K, sig = (np.asarray(v, dtype=float) for v in (F, K, sig))
    sig = np.maximum(sig, 1e-4)
    sT = sig * math.sqrt(max(T, 1e-8))
    d1 = (np.log(F / K) + 0.5 * sT * sT) / sT
    d2 = d1 - sT
    call = F * ncdf(d1) - K * ncdf(d2)
    put = K * ncdf(-d2) - F * ncdf(-d1)
    return np.where(is_call, call, put)


def _erf_pos(a):
    """_erf for a >= 0 (the polynomial part; the caller applies the sign). Same arithmetic as _erf."""
    t = 1.0 / (1.0 + 0.3275911 * a)
    return 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t
                  + 0.254829592) * t * np.exp(-a * a)


INV_SQRT2 = 1.0 / SQRT2


def _flat_doubles(a):
    # Unaligned float64 buffers can expose '=d', which memoryview cannot index.
    flat = a.ravel()
    view = memoryview(flat)
    return view if view.format == 'd' else flat.tolist()


def implied_vol(price, F, K, T, is_call, iters=40):
    """Black-76 implied volatility via safeguarded Newton-Raphson + bisection bracket [0.005, 5.0].
    T may be scalar or broadcastable to price. Rows below intrinsic + 0.05 or non-positive/non-finite
    return NaN."""
    price = np.asarray(price, dtype=float)
    K = np.asarray(K, dtype=float)
    is_call = np.asarray(is_call, dtype=bool)
    F = np.asarray(F, dtype=float)
    if F.shape != price.shape:
        F = np.broadcast_to(F, price.shape)
    intrinsic = np.where(is_call, np.maximum(F - K, 0), np.maximum(K - F, 0))
    valid = (price > intrinsic + 0.05) & (price > 0) & np.isfinite(price)
    out = np.full(price.shape, np.nan)
    if not valid.any():
        return out
    T_arr = np.asarray(T, dtype=float)
    if T_arr.shape != price.shape:
        T_arr = np.broadcast_to(T_arr, price.shape)
    # Typed views return Python doubles and bools directly, without creating
    # five NumPy scalar objects for every valid row in the solve.
    p_flat = _flat_doubles(price)
    F_flat = _flat_doubles(F)
    K_flat = _flat_doubles(K)
    T_flat = _flat_doubles(T_arr)
    c_flat = memoryview(is_call.ravel())
    out_flat = memoryview(out.ravel())
    math_sqrt = math.sqrt
    math_log = math.log
    math_exp = math.exp
    math_erfc = math.erfc
    math_isfinite = math.isfinite
    iterations = range(max(1, int(iters)))
    inv_sqrt2 = INV_SQRT2
    inv_sqrt_2pi = INV_SQRT_2PI
    for idx in memoryview(np.flatnonzero(valid)):
        pv = p_flat[idx]
        Fv = F_flat[idx]
        Kv = K_flat[idx]
        Tv = T_flat[idx]
        if Fv <= 0.0 or Kv <= 0.0 or not (math_isfinite(Fv) and math_isfinite(Kv) and math_isfinite(Tv)):
            continue
        sqrtT = math_sqrt(Tv if Tv > 1e-8 else 1e-8)
        lnFK = math_log(Fv / Kv)
        is_c = c_flat[idx]
        vega_scale = Fv * sqrtT * inv_sqrt_2pi
        lo = 0.005
        hi = 5.0
        # Brenner-Subrahmanyam ATM-like seed clamped well inside [lo, hi]
        sig = 2.506628274631 * (pv / Fv) / sqrtT if abs(lnFK) < 0.05 else 0.25
        if sig <= lo or sig >= hi or not math_isfinite(sig):
            sig = 0.25
        for _ in iterations:
            s = sig if sig > 1e-4 else 1e-4
            sT = s * sqrtT
            d1 = (lnFK + 0.5 * sT * sT) / sT
            d2 = d1 - sT
            n1 = 0.5 * math_erfc(-d1 * inv_sqrt2)
            n2 = 0.5 * math_erfc(-d2 * inv_sqrt2)
            val = (Fv * n1 - Kv * n2) if is_c else (Kv * (1.0 - n2) - Fv * (1.0 - n1))
            diff = val - pv
            if diff < 0.0:
                lo = sig
            else:
                hi = sig
            if -1e-7 <= diff <= 1e-7 or (hi - lo) <= 1e-7:
                lo = hi = sig
                break
            vega = vega_scale * math_exp(-0.5 * d1 * d1)
            if vega > 1e-12:
                cand = sig - diff / vega
                if lo < cand < hi:
                    sig = cand
                else:
                    sig = 0.5 * (lo + hi)
            else:
                sig = 0.5 * (lo + hi)
        out_flat[idx] = 0.5 * (lo + hi)
    return out


def greeks(F, K, T, sig, is_call):
    """Returns dict of arrays: delta, gamma, theta_min (premium pts per trading
    minute, negative), vega (pts per vol point)."""
    K = np.asarray(K, dtype=float)
    is_call = np.asarray(is_call, dtype=bool)
    bad = ~np.isfinite(sig)
    s = np.where(bad, 0.15, sig)
    T = np.asarray(T, dtype=float)
    sqT = np.sqrt(np.maximum(T, 1e-8))         # math.sqrt(max(T, 1e-8)), per row when T is an array
    d1 = (np.log(F / K) + 0.5 * s * s * T) / (s * sqT)
    pdf = npdf(d1)
    cdf = ncdf(d1)
    delta = np.where(is_call, cdf, cdf - 1.0)
    gamma = pdf / (F * s * sqT)
    f_pdf = F * pdf
    theta_year = -(f_pdf * s) / (2 * sqT)
    theta_min = theta_year / 365.0 / 375.0
    vega = f_pdf * sqT / 100.0
    itm = np.where(is_call, F > K, K > F)
    delta = np.where(bad & itm, np.where(is_call, 0.99, -0.99), np.where(bad, np.nan, delta))
    missing = np.where(itm[bad], 0.0, np.nan)
    for arr in (gamma, theta_min, vega):
        arr[bad] = missing
    return {"delta": delta, "gamma": gamma, "theta_min": theta_min, "vega": vega}


def synthetic_forward(strikes, ce, pe, fallback):
    """F from put-call parity at the strikes nearest the fallback where both legs quote."""
    strikes = np.asarray(strikes, float)
    ce = np.asarray(ce, float)
    pe = np.asarray(pe, float)
    ok = np.isfinite(ce) & np.isfinite(pe) & (ce > 0) & (pe > 0)
    if not ok.any() or not fallback or fallback != fallback:
        return fallback
    idx = np.nonzero(ok)[0]
    near = idx[np.argsort(np.abs(strikes[idx] - fallback))[:2]]
    F = float(np.mean(strikes[near] + ce[near] - pe[near]))
    if fallback and abs(F - fallback) > 150:      # parity broken by stale quotes
        return fallback
    return F
