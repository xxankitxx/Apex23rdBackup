"""Premium outcome model: will this option reach its TARGET before its STOP, and how soon?

The reviews' central question ("which option has the highest probability of a meaningful, immediate premium gain
before an unacceptable adverse move") as one closed-form calculation:

1. Full Black-76 repricing (greeks_hi) turns the premium target P0 (1 + up) and stop P0 (1 - dn) into forward
   levels F_up and F_dn: gamma convexity is exact, not a Taylor guess.
2. In the trade's favourable direction the forward is modelled as Brownian motion with drift mu (pts/s, e.g. a
   Kalman velocity) and noise s (pts/sqrt(s), e.g. jump-robust bipower vol). Time decay is folded into the drift:
   the premium loses |theta| per second, which the forward must make up at |delta|, so the effective drift is
   mu - |theta_s| / |delta|.
3. Two absorbing barriers, a = |F_up - F| above and b = |F - F_dn| below: the exit-time densities by the method of
   images (driftless series) times the Girsanov factor for the drift, integrated over [0, h] for every horizon.

Outputs (all probabilities): up_by[h] = target first within h seconds, dn_by[h] = stop first within h,
up_ever = target before stop eventually (scale function), and the barrier distances themselves.
"""
import math

import numpy as np

from . import greeks_hi as G

_K = np.arange(-4, 5)                     # image terms (t < L^2/s^2): the k-th is ~exp(-2 k^2), k=4 -> 1e-14
_SQ2PI = math.sqrt(2.0 * math.pi)


def up_first_ever(a, b, mu, s):
    """P(hit +a before -b) for X = mu t + s W, X0 = 0 (scale function)."""
    if a <= 0:
        return 1.0
    if b <= 0:
        return 0.0
    th = 2.0 * mu / (s * s)
    if abs(th) * max(a, b) < 1e-9:
        return b / (a + b)
    # (1 - e^{th b}) / (e^{-th a} - e^{th b}), written stably for either sign of th
    if th > 0:
        num = -math.expm1(-th * b)                # (1 - e^{-th b}) after multiplying through by e^{-th b}
        den = math.exp(-th * (a + b)) * -1.0 + 1.0
        return num / den
    if -th * a > 700.0:                           # overwhelming headwind: the target is never reached first
        return 0.0
    num = -math.expm1(th * b)
    den = math.exp(-th * a) - math.exp(th * b)
    return num / den


_N = np.arange(1, 9)                      # eigen-terms (t >= L^2/s^2): the n-th is ~exp(-n^2 pi^2 / 2), n=8 -> 1e-137
_N_PI = _N * math.pi
_N_SIGN = np.where(_N % 2 == 1, 1.0, -1.0)
_K2 = 2.0 * _K[None, :]


def _time_grid(end, split):
    lt = np.linspace(math.log(min(end, split) * 1e-4), math.log(end), 240)
    t = np.exp(lt)
    return lt, t, np.diff(lt)


# When both barriers use only the image series, the ordinary 15-minute grid is
# independent of the quote. Keep the original log/linspace/exp rounding.
HORIZONS = (60.0, 180.0, 300.0, 600.0, 900.0)
_DEFAULT_GRID = _time_grid(HORIZONS[-1], HORIZONS[-1])
_DEFAULT_POWER = _DEFAULT_GRID[1] ** 1.5
_DEFAULT_TARGET = np.log(HORIZONS)
for _grid in (*_DEFAULT_GRID, _DEFAULT_POWER, _DEFAULT_TARGET):
    _grid.setflags(write=False)


def _images(x, variance, divisor, *, paired=False):
    """Evaluate one or both directions. Reduce contiguous rows of nine images."""
    exponent = -(x * x) / variance
    if paired or (exponent.dtype == np.float64 and np.geterr()["under"] == "ignore"):
        # Only skip exponentials guaranteed to round to positive zero. Retain
        # NaNs, subnormals and the signs of zero from x / divisor.
        out = np.zeros(exponent.shape) if paired else np.zeros_like(exponent)
        decay = np.exp(exponent, out=out, where=~(exponent < -746.0))
    else:
        decay = np.exp(exponent)
    terms = (x / divisor) * decay
    if paired:
        return terms.transpose(0, 2, 1).copy().sum(axis=2)
    return terms.T.copy().sum(axis=1)


def _exit_densities(a, b, L, mu, s, t, split):
    """Exit densities for both barriers. Share time factors, but preserve the
    original expression and summation order separately for each direction."""
    # The time grid is increasing. At equality the eigenfunction series applies.
    n = np.count_nonzero(t < split)
    if n:
        # Adjacent times for each image make the divisions contiguous.
        tt = t[:n]
        offset = _K2.T * L
        power = _DEFAULT_POWER[:n] if t is _DEFAULT_GRID[1] else tt ** 1.5
        divisor = s * _SQ2PI * power
        variance = 2.0 * s * s * tt
    if n < len(t):
        lam = (_N_PI / L) ** 2 * s * s / 2.0
        scale = (math.pi * s * s / (L * L)) * _N * _N_SIGN
        decay = np.exp(-lam[None, :] * t[n:, None])
    drift = mu * mu * t / (2.0 * s * s)

    # Both directions share the same default time grid. Batch the image
    # terms for ordinary doubles. Keep unusual inputs, other grids and
    # boundary splits on the original per-direction evaluation path.
    # Conservative bounds avoid overflow. Strict underflow retains the
    # order and number of exceptional operations for each direction.
    if (t is _DEFAULT_GRID[1] and n == len(t)
            and type(a) is float and type(b) is float and type(L) is float
            and type(mu) is float and type(s) is float
            and 0.0 < a <= L <= 1e12 and 0.0 < b <= L and abs(mu) <= 1e12 and 1e-12 <= s <= 1e12
            and np.geterr()["under"] == "ignore"):
        x = np.array((a, b))[:, None, None] + offset
        f = _images(x, variance, divisor, paired=True)
        shifts = np.array((mu * a / (s * s), -mu * b / (s * s)))
        f *= np.exp((shifts[:, None] - drift).clip(-700.0, 700.0))
        return f[0].copy(), f[1].copy()

    def density(c, sign):
        f = np.empty_like(t)
        if n:
            f[:n] = _images(c + offset, variance, divisor)
        if n < len(t):
            coef = scale * np.sin(_N_PI * (L - c) / L)
            f[n:] = (coef[None, :] * decay).sum(axis=1)
        return f * np.exp((sign * mu * c / (s * s) - drift).clip(-700.0, 700.0))

    return density(a, +1.0), density(b, -1.0)


def two_barrier(a, b, mu, s, horizons):
    """Competing-risk profile. Returns (up_by, dn_by) arrays aligned with `horizons` (seconds) and up_ever."""
    if horizons is HORIZONS:
        H = HORIZONS[-1]
        target = _DEFAULT_TARGET
    else:
        horizons = np.asarray(horizons, dtype=float)
        H = float(horizons.max())
        target = None
    if a <= 0:
        return np.ones_like(horizons), np.zeros_like(horizons), 1.0
    if b <= 0:
        return np.zeros_like(horizons), np.ones_like(horizons), 0.0
    L = a + b
    split = L * L / (s * s)
    lt, t, delta = _DEFAULT_GRID if H == HORIZONS[-1] and split >= H else _time_grid(H, split)
    fu, fd = _exit_densities(a, b, L, mu, s, t, split)
    fu *= t                                             # d/d(log t) form
    fd *= t
    cu, cd = np.empty_like(fu), np.empty_like(fd)
    cu[0] = cd[0] = 0.0
    (0.5 * (fu[1:] + fu[:-1]) * delta).cumsum(out=cu[1:])
    (0.5 * (fd[1:] + fd[:-1]) * delta).cumsum(out=cd[1:])
    if target is None:
        target = np.log(horizons)
    up_by = np.interp(target, lt, cu).clip(0.0, 1.0)
    dn_by = np.interp(target, lt, cd).clip(0.0, 1.0)
    return up_by, dn_by, up_first_ever(a, b, mu, s)


def premium_outcome(F, K, T, sig, is_call, P0, up, dn, mu, s, horizons=HORIZONS, dsig=0.0):
    """The full premium outcome for buying this option at P0 now.

    F forward, K strike, T years left, sig IV (decimal), P0 premium paid, up / dn target and stop as fractions
    (e.g. 0.10 and 0.10), mu forward drift in pts/s (positive = up), s forward noise in pts/sqrt(s), dsig an IV
    scenario applied to the barrier repricing. Returns a dict or None when the barriers cannot be priced."""
    return _premium_with_greeks(F, K, T, sig, is_call, P0, up, dn, mu, s, horizons, dsig)[0]


def _premium_with_greeks(F, K, T, sig, is_call, P0, up, dn, mu, s, horizons=HORIZONS, dsig=0.0):
    """Also return the same full Greek calculation for this update's display."""
    if not (np.isfinite(F) and np.isfinite(sig) and P0 > 0 and s > 0 and T > 0):
        return None, None
    g = G.all_greeks(F, K, T, sig + dsig, is_call)
    d = float(abs(g["delta"]))
    if d < 1e-3:
        return None, g
    lo, hi = F * 0.8, F * 1.2
    s_up = G.forward_for_premium(P0 * (1.0 + up), K, T, sig + dsig, is_call, lo, hi)
    s_dn = G.forward_for_premium(P0 * (1.0 - dn), K, T, sig + dsig, is_call, lo, hi)
    if not (np.isfinite(s_up) and np.isfinite(s_dn)):
        return None, g
    sgn = 1.0 if is_call else -1.0
    a = sgn * (s_up - F)                                  # favourable distance to the target
    b = sgn * (F - s_dn)                                  # adverse distance to the stop
    theta_s = float(g["theta"]) / G.YEAR_S                # premium per second (negative)
    mu_eff = sgn * mu + theta_s / d                       # decay is a headwind the forward must outrun
    up_by, dn_by, up_ever = two_barrier(max(a, 0.0), max(b, 0.0), mu_eff, s, horizons)
    out = {"a": a, "b": b, "mu_eff": mu_eff, "up_by": up_by, "dn_by": dn_by, "up_ever": up_ever,
           "horizons": np.asarray(horizons, float), "delta": float(g["delta"]), "theta_s": theta_s}
    return out, g
