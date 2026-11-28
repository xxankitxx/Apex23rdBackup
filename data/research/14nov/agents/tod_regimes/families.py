"""tod_regimes: entry TRIGGERS, each in two directions (follow the move = momentum/breakout, fade it = reversal).

Every trigger returns [(i, s)] with s = +1 for an up move, -1 for a down move, read from rows <= i only.
follow -> buy CE on s=+1 (PE on s=-1); fade -> the opposite side. em = one-sigma day move (points, prior data).
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import fam

N = 22501
BUCKETS = ((0, 1800, "a_0915"), (1800, 6300, "b_0945"), (6300, 13500, "c_1100"), (13500, 18900, "d_1300"), (18900, N, "e_1430"))


def bucket(i):
    for a, b, n in BUCKETS:
        if a <= i < b:
            return n
    return None


def stretch(fs, em, Wmin, z, gap):
    """the Wmin-minute move is at least z day-sigmas, read at each minute's last second."""
    W = Wmin * 60
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for i in range(W + 59, N, 60):
        a, b = fs[i], fs[i - W]
        if a == a and b == b:
            mv = a - b
            s = 1 if mv >= z * em else (-1 if mv <= -z * em else 0)
            if s and i - last[s] >= gap:
                out.append((i, s)); last[s] = i
    return out


def edges(up, dn, gap):
    return [(i, 1 if side == "CE" else -1) for i, side, _ in fam._edges(up, dn, gap)]


def brk60(fs, X, em):
    """a new 60-minute extreme with at least 0.15 day-sigmas of 20-minute move behind it."""
    with np.errstate(invalid="ignore"):
        up = (fs > X["hi3600"]) & (X["mom1200"] >= 0.15 * em)
        dn = (fs < X["lo3600"]) & (-X["mom1200"] >= 0.15 * em)
    return edges(up, dn, 1800)


def orb(fs, rng_s=900):
    """first break of the opening range (rows 0..rng_s-1), each side once a day."""
    seg = fs[:rng_s]; seg = seg[np.isfinite(seg)]
    if not len(seg):
        return []
    hi, lo = seg.max(), seg.min()
    out = []; done = set()
    for i in range(rng_s, N):
        f = fs[i]
        if f != f:
            continue
        if 1 not in done and f > hi:
            out.append((i, 1)); done.add(1)
        if -1 not in done and f < lo:
            out.append((i, -1)); done.add(-1)
        if len(done) == 2:
            break
    return out


def dayx(D, X):
    return [(i, 1 if side == "CE" else -1) for i, side, _ in fam.sig_dayx(D, X, age=900, gap=900, t_from=900)]


def meanrev(fs, em, k=0.45, gap=1800):
    """distance from the session's running mean (a time-weighted VWAP stand-in) of at least k day-sigmas."""
    f = np.where(np.isfinite(fs), fs, np.nan)
    ok = np.isfinite(f)
    cs = np.cumsum(np.where(ok, f, 0.0)); cn = np.cumsum(ok)
    mean = cs / np.maximum(cn, 1)
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for i in range(1800 + 59, N, 60):
        if not ok[i]:
            continue
        dv = f[i] - mean[i]
        s = 1 if dv >= k * em else (-1 if dv <= -k * em else 0)
        if s and i - last[s] >= gap:
            out.append((i, s)); last[s] = i
    return out


def trend(fs, X, em, z=0.4, er=0.4, gap=1800):
    """an efficient hour: the 60-minute move is z day-sigmas and its efficiency ratio is at least er."""
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    m, e = X["mom3600"], X["er3600"]
    for i in range(3600 + 59, N, 60):
        if not (m[i] == m[i] and e[i] == e[i]):
            continue
        s = 1 if (m[i] >= z * em and e[i] >= er) else (-1 if (m[i] <= -z * em and e[i] >= er) else 0)
        if s and i - last[s] >= gap:
            out.append((i, s)); last[s] = i
    return out


def turn(fs, em, Wmin=20, z=0.45, back=0.35, amax=900):
    """a stretched Wmin-minute move, then the price gives back `back` of it from its extreme within amax s.
    s = the direction of the ORIGINAL move (so fade = buy the turn, follow = buy the dip in the move)."""
    W = Wmin * 60
    out = []; arm = None
    for i in range(W + 1, N):
        f = fs[i]
        if f != f:
            continue
        b = fs[i - W]
        if b == b and arm is None and i % 60 == 59:
            mv = f - b
            if abs(mv) >= z * em:
                arm = [1 if mv > 0 else -1, b, f, i]
            continue
        if arm is None:
            continue
        s, st, ext, t = arm
        if i - t > amax:
            arm = None
            continue
        ext = max(ext, f) if s > 0 else min(ext, f)
        arm[2] = ext
        imp = s * (ext - st); ret = s * (ext - f)
        if imp > 0 and ret >= back * imp:
            out.append((i, s)); arm = None
    return out


def pb(D, X):
    return [(i, 1 if side == "CE" else -1) for i, side, _ in fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0)]


def sqz(D, X):
    return [(i, 1 if side == "CE" else -1) for i, side, _ in fam.sig_sqz(D, X, W=1200, tight=1.0, buf=3.0, gap=900)]


def triggers(ctx):
    D, X = ctx["D"], ctx["X"]
    fs = D["fs"]; em = ctx["meta"]["em"]
    if not em or em != em:
        return {}
    return {"S5": stretch(fs, em, 5, 0.15, 600), "S10": stretch(fs, em, 10, 0.2, 600), "S20": stretch(fs, em, 20, 0.3, 1200),
            "S20H": stretch(fs, em, 20, 0.5, 1200), "S60": stretch(fs, em, 60, 0.5, 1800), "S60H": stretch(fs, em, 60, 0.7, 1800),
            "BRK60": brk60(fs, X, em), "ORB15": orb(fs, 900), "DAYX": dayx(D, X), "MR": meanrev(fs, em, 0.3),
            "TREND": trend(fs, X, em, 0.3, 0.35), "TURN": turn(fs, em, 20, 0.3), "PB": pb(D, X), "SQZ": sqz(D, X)}


def side_of(s, mode):
    up = (s > 0) == (mode == "follow")
    return "CE" if up else "PE"
