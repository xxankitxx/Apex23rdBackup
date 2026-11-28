"""Shared opening-range signal code for the opening theme's generators (agents/opening/gen_*.py).
Every rule reads fs[:i+1] only at its decision second i (a minute's last second), and day-level inputs known before
the open (prior close / high / low, the gap at 09:15, em). No later information is used."""
import numpy as np


def first_valid(fs):
    w = np.flatnonzero(np.isfinite(fs))
    return int(w[0]) if len(w) else None


def orb_breaks(fs, Nm, until_m, both=False):
    """minute-end breaks of the Nm-minute opening range until minute until_m. Returns [(i, dirn)] - the first break,
    and when both=True also the first break of the other side after it."""
    r = Nm * 60
    seg = fs[:r]; seg = seg[np.isfinite(seg)]
    if len(seg) < r // 2:
        return [], None, None
    hi, lo = float(seg.max()), float(seg.min())
    out = []
    for i in range(r + 59, until_m * 60, 60):
        f = fs[i]
        if f != f:
            continue
        if not out:
            if f > hi:
                out.append((i, 1))
            elif f < lo:
                out.append((i, -1))
            if out and not both:
                break
        else:
            if out[0][1] == 1 and f < lo:
                out.append((i, -1)); break
            if out[0][1] == -1 and f > hi:
                out.append((i, 1)); break
    return out, hi, lo


def minute_ext(fs):
    """per minute k: running max / min of fs over seconds 0 .. 60k+59 and the minute where it was set (causal:
    entry k uses seconds <= 60k+59 only)."""
    nm = len(fs) // 60
    x = fs[:nm * 60].reshape(nm, 60)
    with np.errstate(all="ignore"):
        mh = np.nanmax(x, axis=1); ml = np.nanmin(x, axis=1)
    H = np.fmax.accumulate(np.where(np.isfinite(mh), mh, -np.inf)); L = np.fmin.accumulate(np.where(np.isfinite(ml), ml, np.inf))
    th = np.zeros(nm, int); tl = np.zeros(nm, int)
    for k in range(1, nm):
        th[k] = k if mh[k] >= H[k - 1] else th[k - 1]
        tl[k] = k if ml[k] <= L[k - 1] else tl[k - 1]
    return H, L, th, tl


def qxf(ctx, k0=60, k1=330, rcap=0.9, nth_max=None, dm_max=None, age_min=None, exits=None, expiry=False, tag="qxf"):
    """Quiet-day extreme fade. At a minute-end k >= k0 where the smoothed forward closes beyond the session high
    (low) as it stood at the previous minute-end - the first minute of such a run - buy a put (call), when the
    session's range so far is at most rcap x em (a quiet, two-sided day). Optional: at most nth_max such breaks on
    that side so far, the move from the open in the break's direction at most dm_max x em, the old extreme at least
    age_min minutes old. Rows <= i only."""
    D = ctx["D"]
    if bool(D["dte0"]) != bool(expiry):
        return []
    em = ctx["meta"]["em"]
    if not em:
        return []
    fs = D["fs"]
    H, L, th, tl = minute_ext(fs)
    w = np.flatnonzero(np.isfinite(fs))
    if not len(w):
        return []
    op = fs[w[0]]
    out = []; nth = {1: 0, -1: 0}
    for k in range(5, min(k1, len(H))):
        i = 60 * k + 59
        f = fs[i]
        if f != f or not np.isfinite(H[k - 1]) or not np.isfinite(H[k - 2]):
            continue
        prev = fs[i - 60]
        for dirn, ref, ref2, tt in ((1, H[k - 1], H[k - 2], th[k - 1]), (-1, L[k - 1], L[k - 2], tl[k - 1])):
            hit = (f > ref) if dirn == 1 else (f < ref)
            if not hit:
                continue
            if prev == prev and ((prev > ref2) if dirn == 1 else (prev < ref2)):
                continue
            nth[dirn] += 1
            if k < k0:
                continue
            if (H[k - 1] - L[k - 1]) > rcap * em:
                continue
            if nth_max is not None and nth[dirn] > nth_max:
                continue
            if dm_max is not None and dirn * (f - op) > dm_max * em:
                continue
            if age_min is not None and (k - 1 - tt) < age_min:
                continue
            side = "PE" if dirn == 1 else "CE"
            out.append((i, side, tag, exits) if exits else (i, side, tag))
    return out
