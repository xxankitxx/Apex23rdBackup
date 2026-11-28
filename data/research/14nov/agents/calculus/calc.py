"""calculus: the smoothed future as a trajectory. Causal local-polynomial (one-sided Savitzky-Golay) derivatives,
energy ratios and a spring (oscillator) view, plus the entry rules built on them. Every array at row i reads rows <= i.

Kinematics at scale W (seconds): a least-squares polynomial fitted to the last W seconds of fs, in u = t / W
(u in (-W, 0] / W), evaluated at the newest second u = 0:
    c1 = slope   (points per W at the newest second)          -> velocity
    c2 = curvature (x(u) = c0 + c1 u + c2 u^2)                 -> acceleration = 2 c2 (points per W^2)
    c3 (cubic fit) -> jerk
Normalised by the one-sigma move expected over W:  emW = em_day * sqrt(W / 22500).
"""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
from apex import fastlab as FL

N = FL.N
DAY_S = 22500.0
_K = {}


def kernels(W, deg=2):
    key = (W, deg)
    if key not in _K:
        u = np.arange(-W + 1, 1, dtype=float) / W
        A = np.vander(u, deg + 1, increasing=True)
        _K[key] = np.linalg.pinv(A)
    return _K[key]


def clean(fs):
    x = FL._ffill0(np.asarray(fs, float))
    ok = np.isfinite(x)
    first = int(np.argmax(ok)) if ok.any() else len(x)
    if first < len(x):
        x[:first] = x[first]
    return x, first


def cfilt(x, k, first):
    """y[i] = sum_m k[W-1-m] x[i-m]: the fit's coefficient over rows i-W+1 .. i (causal)."""
    W = len(k)
    y = np.convolve(x, k[::-1])[:len(x)]
    y[:first + W - 1] = np.nan
    return y


def kin(fs, W, deg=2):
    x, first = clean(fs)
    P = kernels(W, deg)
    return [cfilt(x, P[j], first) for j in range(deg + 1)]


def em_day(ctx):
    em = ctx["meta"].get("em")
    if em is None or not np.isfinite(em) or em <= 0:
        em = float(np.nanmedian(ctx["X"]["em15"])) * 5.0
    return float(em)


def features(ctx, scales=(120, 300, 600, 1200)):
    """per-second kinematics of the day; all causal."""
    D, X = ctx["D"], ctx["X"]
    fs = D["fs"]
    em = em_day(ctx)
    F = dict(em=em)
    for W in scales:
        c = kin(fs, W, 2)
        e = em * np.sqrt(W / DAY_S)
        F[f"v{W}"] = c[1] / e                    # velocity in sigmas of the W-move
        F[f"a{W}"] = c[2] / e                    # curvature (half the acceleration) in the same units
        F[f"c1_{W}"] = c[1]; F[f"c2_{W}"] = c[2]
    x, first = clean(fs)
    r15 = FL.lagdiff(x, 15)
    r15[:first + 15] = np.nan
    for W in (300, 600, 1200):
        rv = FL.roll_sum(np.where(np.isfinite(r15), r15 * r15, 0.0), W) / 15.0      # variance over W, points^2
        rv[:first + W] = np.nan
        F[f"ke{W}"] = F[f"c1_{W}"] ** 2 / np.where(rv > 0, rv, np.nan)            # kinetic / thermal energy
    for L in (600, 1200, 1800, 3600):
        F[f"d{L}"] = X[f"mom{L}"] / em             # displacement over L, day sigmas
    eq = FL.ema(x, 1800.0)
    F["x1800"] = (x - eq) / em                     # distance from a 30-min equilibrium, day sigmas
    F["i"] = np.arange(N)
    return F


def edges(up, dn, gap, tag=""):
    """first row of each stretch of a condition, at most one signal per gap seconds per side."""
    out = []
    for side, m in (("CE", up), ("PE", dn)):
        m = np.asarray(m, bool)
        w = np.flatnonzero(m & ~np.r_[False, m[:-1]])
        last = -10 ** 9
        for i in w:
            if i - last >= gap:
                out.append((int(i), side, tag))
                last = i
    return sorted(out)


def tod(i, t0, t1):
    k = np.arange(N)
    return (k >= t0) & (k <= t1)


# ── entry rules ──────────────────────────────────────────────────────────────────────────────────────────────────────
def fade_brake(F, Ld=1200, z=0.6, w=300, tau=0.25, gap=1200, t0=0, t1=N):
    """the move has gone z day-sigmas over Ld and is still going, but braking hard: the fitted parabola over the last
    w seconds stops within tau * w seconds (u* = -c1 / 2 c2). Buy against the move before it turns."""
    d = F[f"d{Ld}"]; c1 = F[f"c1_{w}"]; c2 = F[f"c2_{w}"]
    with np.errstate(all="ignore"):
        ustar = -c1 / (2.0 * c2)
        brake = (ustar > 0) & (ustar <= tau)
        T = tod(None, t0, t1)
        up_move = (d >= z) & (c1 > 0) & (c2 < 0) & brake & T          # up move braking -> buy a put
        dn_move = (d <= -z) & (c1 < 0) & (c2 > 0) & brake & T         # down move braking -> buy a call
    return edges(dn_move, up_move, gap, "brake")


def fade_turn(F, Ld=1200, z=0.6, w=300, v0=0.0, gap=1200, t0=0, t1=N):
    """the move has gone z day-sigmas over Ld and the local velocity (w-fit slope) has reversed: buy the reversal."""
    d = F[f"d{Ld}"]; v = F[f"v{w}"]
    with np.errstate(all="ignore"):
        T = tod(None, t0, t1)
        up_move = (d >= z) & (v < -v0) & T
        dn_move = (d <= -z) & (v > v0) & T
    return edges(dn_move, up_move, gap, "turn")


def fade_inflect(F, Ld=1200, z=0.6, w=300, a0=0.0, gap=1200, t0=0, t1=N):
    """the move has gone z day-sigmas and is still moving, but its acceleration now opposes it (velocity peaked)."""
    d = F[f"d{Ld}"]; v = F[f"v{w}"]; a = F[f"a{w}"]
    with np.errstate(all="ignore"):
        T = tod(None, t0, t1)
        up_move = (d >= z) & (v > 0) & (a < -a0) & T
        dn_move = (d <= -z) & (v < 0) & (a > a0) & T
    return edges(dn_move, up_move, gap, "inflect")


def ignite(F, w=300, v0=1.0, a0=0.3, Lq=1800, q=0.3, gap=1200, t0=0, t1=N):
    """velocity and acceleration agree and are large while the longer displacement is still small: follow."""
    v = F[f"v{w}"]; a = F[f"a{w}"]; d = F[f"d{Lq}"]
    with np.errstate(all="ignore"):
        T = tod(None, t0, t1)
        quiet = np.abs(d) <= q
        up = (v >= v0) & (a >= a0) & quiet & T
        dn = (v <= -v0) & (a <= -a0) & quiet & T
    return edges(up, dn, gap, "ignite")


def agree(F, v0=0.5, scales=(120, 600, 1200), wa=600, gap=1200, t0=0, t1=N):
    """velocity agrees across scales and the middle scale accelerates the same way: follow."""
    with np.errstate(all="ignore"):
        T = tod(None, t0, t1)
        up = T.copy(); dn = T.copy()
        for W in scales:
            up &= F[f"v{W}"] >= v0; dn &= F[f"v{W}"] <= -v0
        up &= F[f"a{wa}"] > 0; dn &= F[f"a{wa}"] < 0
    return edges(up, dn, gap, "agree")


def energy(F, W=600, k0=2.0, follow=True, gap=1200, t0=0, t1=N, vmin=0.5):
    """directed energy: the W-fit's squared slope against the W-window's thermal variance above k0."""
    ke = F[f"ke{W}"]; v = F[f"v{W}"]
    with np.errstate(all="ignore"):
        T = tod(None, t0, t1)
        hot = (ke >= k0) & (np.abs(v) >= vmin) & T
        up = hot & (v > 0); dn = hot & (v < 0)
    return edges(up, dn, gap, "ke") if follow else edges(dn, up, gap, "kef")


def spring(F, x0=0.5, w=300, v0=0.0, gap=1200, t0=0, t1=N):
    """far from the 30-min equilibrium (x0 day sigmas) and the local velocity points back toward it: buy toward it."""
    x = F["x1800"]; v = F[f"v{w}"]
    with np.errstate(all="ignore"):
        T = tod(None, t0, t1)
        ce = (x <= -x0) & (v > v0) & T
        pe = (x >= x0) & (v < -v0) & T
    return edges(ce, pe, gap, "spring")


# ── the spring: distance from a moving equilibrium (EMA), entered as soon as it is stretched (no waiting for a turn) ──
def xdist(ctx, tau):
    """(fs - EMA_tau(fs)) / em_day, causal."""
    x, first = clean(ctx["D"]["fs"])
    eq = FL.ema(x, float(tau))
    out = (x - eq) / em_day(ctx)
    out[:first + 60] = np.nan
    return out


def spring0(ctx, F, tau=1800, x0=0.25, gap=1200, t0=0, t1=N, minute=False):
    """buy toward the equilibrium the first second the price is x0 day-sigmas away from its tau-second EMA."""
    key = f"xd{tau}"
    if key not in F:
        F[key] = xdist(ctx, tau)
    x = F[key]
    T = tod(None, t0, t1)
    if minute:                                     # decide only at each minute's last second
        mm = np.zeros(N, bool); mm[59::60] = True
        T = T & mm
    with np.errstate(all="ignore"):
        ce = (x <= -x0) & T
        pe = (x >= x0) & T
    if minute:
        return _edges_sparse(ce, pe, gap, "spr0")
    return edges(ce, pe, gap, "spr0")


def _edges_sparse(ce, pe, gap, tag):
    """for minute-sampled masks: a signal when the condition holds at a decision minute and did not at the previous one."""
    out = []
    for side, m in (("CE", ce), ("PE", pe)):
        w = np.flatnonzero(m)
        last = -10 ** 9; prev = -10 ** 9
        for i in w:
            if i - prev > 60 and i - last >= gap:
                out.append((int(i), side, tag)); last = i
            prev = i
    return sorted(out)


def projectile(ctx, F, p0=0.4, m_from=60, gap=1800, t1=N):
    """day-so-far quadratic fit at each minute end: the day moved one way (endpoint velocity >= p0 day sigmas over
    the day) but the parabola bends back (curvature opposite): buy against the day's direction."""
    x, first = clean(ctx["D"]["fs"])
    em = em_day(ctx)
    ce = np.zeros(N, bool); pe = np.zeros(N, bool)
    for m in range(m_from, 345):
        j = 60 * m + 59
        if j >= N or j > t1:
            break
        ys = x[first: j + 1: 60]
        if len(ys) < 10:
            continue
        u = (np.arange(len(ys)) - (len(ys) - 1)) / (len(ys) - 1)
        cf = np.linalg.lstsq(np.vander(u, 3, increasing=True), ys, rcond=None)[0]
        pv, pa = cf[1] / em, cf[2] / em
        if pv >= p0 and pa < 0:
            pe[j] = True
        elif pv <= -p0 and pa > 0:
            ce[j] = True
    return _edges_sparse(ce, pe, gap, "proj")


# ── persistence near expiry (s06-s08: motion persists on the session before expiry and the day's displacement
#    persists on expiry day, on 2022-24 minute bars AND the found split; nowhere else) ────────────────────────────
def kin_lazy(ctx, F, W):
    if f"v{W}" not in F:
        c = kin(ctx["D"]["fs"], W, 2)
        e = F["em"] * np.sqrt(W / DAY_S)
        F[f"v{W}"] = c[1] / e; F[f"a{W}"] = c[2] / e
    return F[f"v{W}"], F[f"a{W}"]


def dopen(ctx, F):
    if "dopen" not in F:
        x, first = clean(ctx["D"]["fs"])
        o = (x - x[first]) / F["em"]
        o[:first + 60] = np.nan
        F["dopen"] = o
    return F["dopen"]


def vel_follow(ctx, F, W=2400, v0=2.0, acc=True, dtes=(1,), step=60, t0=900, t1=N, tag="vel"):
    """motion persists: while the W-second fitted velocity is v0 sigmas (and, with acc, the curvature agrees), a
    signal at each decision minute in its direction; the account takes the first one whenever it is flat."""
    if int(ctx["D"]["dte"]) not in dtes:
        return []
    v, a = kin_lazy(ctx, F, W)
    out = []
    for i in range(max(59, t0), min(N, t1 + 1), step):
        vi = v[i]
        if vi != vi or abs(vi) < v0:
            continue
        if acc and not (a[i] == a[i] and np.sign(a[i]) == np.sign(vi)):
            continue
        out.append((i, "CE" if vi > 0 else "PE", tag))
    return out


def open_follow(ctx, F, z=0.5, dtes=(0,), step=60, t0=900, t1=N, vW=None, tag="dopen"):
    """the day's displacement from the open persists: while |fs - open| >= z day sigmas, a signal each decision
    minute in its direction (optionally only when the vW velocity agrees)."""
    if int(ctx["D"]["dte"]) not in dtes:
        return []
    d = dopen(ctx, F)
    v = kin_lazy(ctx, F, vW)[0] if vW else None
    out = []
    for i in range(max(59, t0), min(N, t1 + 1), step):
        di = d[i]
        if di != di or abs(di) < z:
            continue
        if v is not None and not (v[i] == v[i] and np.sign(v[i]) == np.sign(di)):
            continue
        out.append((i, "CE" if di > 0 else "PE", tag))
    return out
