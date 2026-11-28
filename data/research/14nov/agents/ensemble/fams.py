"""ensemble: the simple entry families the scheduler chooses from. Each family(ctx) -> [(i, side)], rows <= i only.

Price-only families (work on every session, with or without captured minute data):
  fade W,z     buy AGAINST a W-minute move of z day-sigmas (meta em), read at each minute's last second, at most one
               signal per side per W minutes (lab1s.sig_fade generalised; the four-year family)
  mom W,z      buy WITH a W-minute move of z day-sigmas, the first minute of each stretch, at most one per side per
               W minutes (the expiry-day gamma-momentum idea; on normal days a breakout in sigma units)
  orbf n       the first minute-close beyond the n-minute opening range (raw forward) -> buy the other way (fade);
               orbk n = the same break followed
  ofade z      the move since the open reaches z day-sigmas at a minute close (from 09:45) -> fade it, once a side
  pb           the champion's 20-minute pullback (fam.sig_pb, its parameters)
  x10          the champion's expiry-day 10-minute breakout (lab1s.sig_exp), on any day type
  brk          fam.sig_brk W=1200 vmin=40 (a 20-minute breakout); dayx = fam.sig_dayx; sqz = fam.sig_sqz
External families (snapshots in ext/, copied 14 Nov from the vwap, meanrev and opening agents, unchanged):
  vband        the 2-sd VWAP band fade (vwap agent), any time 09:45-14:45 here (the scheduler picks the hours)
  mrU          Bollinger re-entry + exhaustion union (meanrev agent), its own 10:00-14:00 window
  qxf          quiet-day session-extreme fade (opening agent)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ext"))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np
from apex import fastlab as FL
import fam, lab1s

N = FL.N


def _em(ctx):
    em = ctx["meta"].get("em")
    return float(em) if em else None


def fade(ctx, W, z):
    em = _em(ctx)
    if not em:
        return []
    fs = ctx["D"]["fs"]; L = W * 60
    out = []; last = {"CE": -10 ** 9, "PE": -10 ** 9}
    for i in range(L + 59, N, 60):
        a, b = fs[i], fs[i - L]
        if a == a and b == b:
            mv = a - b
            side = "PE" if mv >= z * em else ("CE" if mv <= -z * em else None)
            if side and i - last[side] >= L:
                out.append((i, side)); last[side] = i
    return out


def mom(ctx, W, z):
    em = _em(ctx)
    if not em:
        return []
    fs = ctx["D"]["fs"]; L = W * 60
    out = []; last = {"CE": -10 ** 9, "PE": -10 ** 9}; prev = {"CE": False, "PE": False}
    for i in range(L + 59, N, 60):
        a, b = fs[i], fs[i - L]
        up = dn = False
        if a == a and b == b:
            up = (a - b) >= z * em; dn = (a - b) <= -z * em
        for side, on in (("CE", up), ("PE", dn)):
            if on and not prev[side] and i - last[side] >= L:
                out.append((i, side)); last[side] = i
            prev[side] = on
    return sorted(out)


def _orb(ctx, n, until=150, follow=False):
    fw = FL._ffill0(np.asarray(ctx["D"]["fwd"], float))
    seg = fw[: n * 60]
    seg = seg[np.isfinite(seg)]
    if len(seg) < 60:
        return []
    hi, lo = seg.max(), seg.min()
    for b in range(n, until):
        i = 60 * b + 59
        c = fw[i]
        if c != c:
            continue
        if c > hi:
            return [(i, "CE" if follow else "PE")]
        if c < lo:
            return [(i, "PE" if follow else "CE")]
    return []


def orbf(ctx, n):
    return _orb(ctx, n)


def orbk(ctx, n):
    return _orb(ctx, n, follow=True)


def ofade(ctx, z, b0=30, b1=330):
    em = _em(ctx)
    if not em:
        return []
    fs = ctx["D"]["fs"]
    w = np.flatnonzero(np.isfinite(fs))
    if not len(w):
        return []
    op = fs[w[0]]; out = []; done = set()
    for b in range(b0, b1):
        i = 60 * b + 59
        f = fs[i]
        if f != f:
            continue
        m = (f - op) / em
        if m >= z and "PE" not in done:
            out.append((i, "PE")); done.add("PE")
        elif m <= -z and "CE" not in done:
            out.append((i, "CE")); done.add("CE")
    return out


def pb(ctx):
    return [(i, s) for i, s, _ in fam.sig_pb(ctx["D"], ctx["X"], W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0)]


def x10(ctx):
    return [(i, s) for i, s, _ in lab1s.sig_exp(ctx["D"], ctx["X"])]


def brk(ctx):
    return [(i, s) for i, s, _ in fam.sig_brk(ctx["D"], ctx["X"], W=1200, vmin=40.0)]


def dayx(ctx):
    return [(i, s) for i, s, _ in fam.sig_dayx(ctx["D"], ctx["X"], age=900)]


def sqz(ctx):
    return [(i, s) for i, s, _ in fam.sig_sqz(ctx["D"], ctx["X"], W=1200, tight=1.0)]


def vband(ctx, z=2.0):
    import vwap_lib as VL, sigs as S
    V = VL.vwap(ctx)
    return [(i, s) for i, s, *_ in S.fade(ctx, V, unit="sd", z=z, t0=1800, t1=19800, gap=1800, ex=None, tag="vb")]


_MR = None


def mrU(ctx):
    global _MR
    if _MR is None:
        import mr_lib
        _MR = mr_lib.make(dict(kind=['re', 'ex'], tau=300, z0=2.5, f=0.5, tau_ex=600, z0_ex=2.0, t0=2700, t1=17100, hold=1800,
                               exp=dict()))       # exp=dict(): expiry days too (the agent's finalist had none)
    return [(s[0], s[1]) for s in _MR(ctx)]


def qxf(ctx):
    import openlib
    return [(s[0], s[1]) for s in openlib.qxf(ctx, k0=60, rcap=0.9, expiry=bool(ctx["D"]["dte0"]))]


FAMS = {
    "fade10_4": lambda c: fade(c, 10, 0.4), "fade10_5": lambda c: fade(c, 10, 0.5), "fade20_45": lambda c: fade(c, 20, 0.45),
    "fade20_6": lambda c: fade(c, 20, 0.6), "fade30_6": lambda c: fade(c, 30, 0.6), "fade60_5": lambda c: fade(c, 60, 0.5),
    "fade60_7": lambda c: fade(c, 60, 0.7), "fade90_8": lambda c: fade(c, 90, 0.8),
    "mom5_2": lambda c: mom(c, 5, 0.2), "mom10_3": lambda c: mom(c, 10, 0.3), "mom20_4": lambda c: mom(c, 20, 0.4),
    "mom30_5": lambda c: mom(c, 30, 0.5),
    "orbf15": lambda c: orbf(c, 15), "orbf30": lambda c: orbf(c, 30), "orbk15": lambda c: orbk(c, 15),
    "ofade5": lambda c: ofade(c, 0.5),
    "pb": pb, "x10": x10, "brk": brk, "dayx": dayx, "sqz": sqz,
    "vband": vband, "mrU": mrU, "qxf": qxf,
}

EXITS = {"def": {}, "h30": {"hold": 1800}, "w": {"sl": 0.30, "trail": 40.0, "hold": 1800}, "w60": {"sl": 0.25, "trail": 60.0, "hold": 2700}}
