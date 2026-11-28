"""vec: a fast path for neighbourhood scans of SQ2 (the contraction-expansion entry).

The class in ideas2.py is the definition. This module builds the same signals with array maths and walks them with
gridlib.walk (the play loop's twin), one position at a time, so that 20 parameter settings cost seconds instead of
ten minutes. s06 checks that the default setting reproduces the class's 26 trades exactly before anything is scanned.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gridlib as GL  # noqa: E402
import slim  # noqa: E402
import tbase  # noqa: E402

N = GL.N


def hm(i):
    m = 555 + int(i) // 60
    return f"{m // 60:02d}:{m % 60:02d}"


def prep(day):
    D, L = slim.load(day)
    fwd = L.fwd
    fs = GL.ema(fwd)
    fage = np.zeros(N, dtype=np.int64)
    prev, a = np.nan, 10 ** 6
    for r in range(N):
        f = fwd[r]
        if f == f:
            a = a + 1 if f == prev else 0
            prev = f
        else:
            a += 1
        fage[r] = a
    ok = np.isfinite(fs)
    first = int(np.argmax(ok))
    rng = []
    for k in range(N // 900):
        seg = fs[900 * k:900 * k + 900]
        seg = seg[np.isfinite(seg)]
        if len(seg):
            rng.append(float(seg.max() - seg.min()))
    typ = np.full(N // 900 + 2, np.nan)            # typ[nb] = median range of the first nb completed blocks
    for nb in range(3, len(rng) + 1):
        typ[nb] = float(np.median(rng[:nb]))
    o = float(fs[first])
    # the day's trend efficiency as tbase.Base.er_day(): |fs - open| / sum of |5-minute moves| at completed boundaries
    c5 = np.concatenate([[o], fs[299::300]])
    c5 = np.where(np.isfinite(c5), c5, o)
    cum = np.concatenate([[0.0], np.cumsum(np.abs(np.diff(c5)))])
    path5 = cum[np.arange(N) // 300]
    with np.errstate(all="ignore"):
        er = np.abs(fs - o) / np.where(path5 > 0, path5, np.nan)
        rhi = np.fmax.accumulate(np.where(ok, fs, -np.inf))
        rlo = np.fmin.accumulate(np.where(ok, fs, np.inf))
        pos = (fs - rlo) / np.where(rhi - rlo > 0, rhi - rlo, np.nan)
    b, g = L.bnf, L.fin
    bo = b[np.isfinite(b) & (b > 0)][0]
    go = g[np.isfinite(g) & (g > 0)][0]
    sis = np.where((b > bo) & (g > go), 1, np.where((b < bo) & (g < go), -1, 0))
    return dict(day=day, D=D, L=L, fs=fs, s=pd.Series(fs), fage=fage, open=o, typ=typ, black=D["black"],
                dte0=bool(L.dte0), picker=GL._Picker(), er_day=er, pos=pos, sis=sis, rhi=rhi, rlo=rlo)


def sq2_events(P, W=900, G=60, C=0.6, M0=0.0015, BUF=1.0, mode="with"):
    """candidate (row, side) of the SQ2 rule before the one-per-REARM limit.
    mode: "with" = the rule (break on the day's side); "against" = the break against the day; "any" = either break,
    the day's direction ignored (controls for what the day-state adds)."""
    s, fs = P["s"], P["fs"]
    bh = s.rolling(W, min_periods=1).max().shift(G + 1).to_numpy()
    bl = s.rolling(W, min_periods=1).min().shift(G + 1).to_numpy()
    rx = s.rolling(G, min_periods=1).max().shift(1).to_numpy()
    rn = s.rolling(G, min_periods=1).min().shift(1).to_numpy()
    nb = np.arange(N) // 900
    typ = P["typ"][nb]
    mv = fs - P["open"]
    m0 = M0 * P["open"]
    with np.errstate(invalid="ignore"):
        tight = (bh - bl) <= C * typ
        ub = tight & (fs > bh + BUF) & (rx <= bh + BUF)
        db = tight & (fs < bl - BUF) & (rn >= bl - BUF)
        if mode == "with":
            up, dn = ub & (mv >= m0), db & (mv <= -m0)
        elif mode == "against":
            up, dn = ub & (mv <= -m0), db & (mv >= m0)
        else:
            up, dn = ub, db
        dn = dn & ~up
    ev = [(int(i), "CE") for i in np.flatnonzero(up)] + [(int(i), "PE") for i in np.flatnonzero(dn)]
    ev.sort()
    return ev, dict(bh=bh, bl=bl, typ=typ, mv=mv)


def seq(P, events, rearm=900, T0=45 * 60, T1=315 * 60, T1X=300 * 60, p=None, keep=None):
    """the events as the class would trade them: one signal per side per `rearm` s (counted whether or not it can be
    taken), one position at a time, the base class's gates, fastlab's fills. keep(i, side) -> False drops a signal
    AFTER it has been counted (a yes/no day-state condition on top of the rule)."""
    L, fs, black, fage = P["L"], P["fs"], P["black"], P["fage"]
    pp = p or (tbase.PX if P["dte0"] else tbase.PN)
    t1 = T1X if P["dte0"] else T1
    last_sig = {"CE": -10 ** 9, "PE": -10 ** 9}
    out = []
    un = []                       # row intervals in which the strategy is not stepped (its own fills)
    hold = (-1, -1)               # rows in which it is stepped while holding
    last_exit = -10 ** 9
    for i, side in events:
        if any(a <= i <= b for a, b in un[-2:]):
            continue
        if i - last_sig[side] < rearm:
            continue
        last_sig[side] = i
        if hold[0] <= i <= hold[1]:
            continue
        if keep is not None and not keep(i, side):
            continue
        if i < T0 or i > t1 or i - last_exit < pp["cool"] or fage[i] >= 5:
            continue
        t = GL.walk(L, fs, black, i, side, pp, P["picker"])
        if t is None:
            continue
        t.update(day=P["day"], t_in=hm(t["i_in"]), t_out=hm(t["i_out"]), i_sig=i, dte0=P["dte0"], tag="",
                 bidpath=np.array(L.bid[t["i_in"]:t["i_out"] + 1, L.col[(int(t["K"]), side)]], dtype=float))
        out.append(t)
        un.append((i + 1, t["i_in"]))
        un.append((t["i_dec"] + 1, t["i_out"]))
        hold = (t["i_in"] + 1, t["i_dec"])
        last_exit = t["i_dec"]
    return out
