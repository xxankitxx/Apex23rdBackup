"""failed_brk: failed-breakout (look-above-and-fail / look-below-and-fail) events, causal only.

A LEVEL is a price the smoothed forward fs has respected:
  rw1200 / rw3600   the highest fs of the previous 20 / 60 minutes (rows i-W .. i-1), standing >= age s
  day               the day's high so far (rows 0 .. i-1), standing >= age s
  or15 / or30       the opening range high of the first 15 / 30 minutes (fixed once the range closes)
  pdx               the prior session's high (spot coordinates of today's forward)
(mirrored for lows: the same machine on -fs.)

An EPISODE starts at the first row t where fs > level (the break), the level frozen at its value then. Track the
poke P = max(fs[t..k]) - level. The break FAILS at the first row k with fs[k] <= level - c, inside ww s of t and with
P <= pmax so far -> buy AGAINST the break at row k (upper failure -> PE, lower failure -> CE).
Every quantity at row k is computed from rows <= k."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
from collections import deque
import numpy as np
import lab1s
from apex import fastlab as FL

N = FL.N
NO = 999.0
_ORDER = None


def _order():
    global _ORDER
    if _ORDER is None:
        _ORDER = sorted(lab1s.meta().keys())
    return _ORDER


def prior_levels(day, fs, rec=False):
    """prior session high / low in the forward's coordinates (spot = future minus that session's basis)."""
    M = lab1s.meta(); od = _order()
    if day not in M:
        return None
    k = od.index(day)
    if k < 1:
        return None
    m, P = M[day], M[od[k - 1]]
    sp = lambda q, a: np.asarray(q[a], float) - float(q["basis"])
    off = 0.0
    if rec and np.isfinite(fs[59]):
        off = float(fs[59] - sp(m, "c")[0])
        if abs(off) > 60:
            off = 0.0
    return dict(pdh=float(np.nanmax(sp(P, "h"))) + off, pdl=float(np.nanmin(sp(P, "l"))) + off)


def _ff(a):
    a = np.asarray(a, float).copy()
    ok = np.isfinite(a)
    if not ok.any():
        return a
    idx = np.where(ok, np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    out = a[idx]
    out[:np.argmax(ok)] = np.nan
    return out


def _scan(S, kind, W=None, level=None, age_min=120, t_from=600, t_to=None, cs=(2.0, 6.0, 12.0), ww=1800, pmax=90.0,
          away=0.0):
    """episodes on S (upper breaks). kind: 'rw' (rolling W, rows i-W..i-1), 'day' (rows 0..i-1), 'fix' / 'pd' (a fixed
    level; a new episode needs fs to have been at or below it for >= age_min s). Returns fail events as dicts."""
    t_to = t_to or (345 * 60)
    S = _ff(S)
    n = len(S)
    ar = np.arange(n)
    Sx = np.where(np.isfinite(S), S, -np.inf)
    if kind == "rw":
        Lv = FL.roll_ext(S, W)[0]
    elif kind == "day":
        rm = np.maximum.accumulate(Sx)
        Lv = np.r_[np.nan, rm[:-1]]
        Lv[~np.isfinite(Lv)] = np.nan
        arg = np.maximum.accumulate(np.where(Sx >= rm, ar, 0))
        argp = np.r_[-1, arg[:-1]]
    else:
        Lv = np.full(n, float(level))
        la = np.maximum.accumulate(np.where(Sx > level, ar, -10 ** 9))
        lap = np.r_[-10 ** 9, la[:-1]]
    with np.errstate(invalid="ignore"):
        cand = np.flatnonzero((S > Lv) & (ar >= t_from) & (ar <= t_to))
    out = []; busy = -1; nep = 0
    for i in cand:
        if i <= busy:
            continue
        L = float(Lv[i])
        if kind == "rw":
            w0 = max(0, i - W)
            j = w0 + int(np.nanargmax(S[w0:i]))
        elif kind == "day":
            j = int(argp[i])
        if kind in ("rw", "day"):
            age = i - j
            if age < age_min:
                continue
            depth = float(L - np.nanmin(S[j:i]))
        else:
            age = 10 ** 6
            if i - lap[i] < age_min:
                continue
            depth = float(L - np.nanmin(S[max(0, i - 1800):i]))
            if kind == "pd" and depth < away:
                continue
        nep += 1
        seg = S[i:min(n, i + ww + 1)]
        P = np.maximum.accumulate(np.where(np.isfinite(seg), seg, -np.inf)) - L
        cz = np.flatnonzero(P > pmax)
        cancel = int(cz[0]) if len(cz) else len(seg)
        last = 0; nf = 0
        for c in cs:
            fz = np.flatnonzero(seg[1:cancel] <= L - c)
            if len(fz):
                f = int(fz[0]) + 1
                out.append(dict(k=int(i + f), t=int(i), Lv=L, age=int(age), depth=depth, P=float(P[f]), ttf=f, c=c, ep=nep))
                last = max(last, f); nf += 1
        end = last if nf == len(cs) else cancel
        busy = i + end
    return out


FAMS = ("rw1200", "rw3600", "day", "or15", "or30", "pdx")


def raw_events(ctx, fams=FAMS, cs=(2.0, 6.0, 12.0), ww=1800, age_min=120, pmax_em=0.5):
    """every failed break of every family, both directions, with entry-time features (rows <= k)."""
    D, X = ctx["D"], ctx["X"]
    fs = D["fs"]; em = float(ctx["meta"]["em"] or np.nan)
    pmax = pmax_em * em if em == em else 90.0
    rec = ctx["day"] in __import__("arena").REC
    PL = prior_levels(ctx["day"], fs, rec)
    out = []
    for sg in (1, -1):
        S = sg * fs
        for fam in fams:
            if fam == "rw1200":
                ev = _scan(S, "rw", W=1200, age_min=age_min, t_from=600, cs=cs, ww=ww, pmax=pmax)
            elif fam == "rw3600":
                ev = _scan(S, "rw", W=3600, age_min=age_min, t_from=900, cs=cs, ww=ww, pmax=pmax)
            elif fam == "day":
                ev = _scan(S, "day", age_min=age_min, t_from=900, cs=cs, ww=ww, pmax=pmax)
            elif fam in ("or15", "or30"):
                R = 900 if fam == "or15" else 1800
                seg = S[:R]; seg = seg[np.isfinite(seg)]
                if not len(seg):
                    continue
                ev = _scan(S, "fix", level=float(seg.max()), age_min=60, t_from=R, cs=cs, ww=ww, pmax=pmax)
            elif fam == "pdx":
                if PL is None:
                    continue
                lv = PL["pdh"] if sg > 0 else -PL["pdl"]
                ev = _scan(S, "pd", level=lv, age_min=600, t_from=300, cs=cs, ww=ww, pmax=pmax, away=0.0)
            for e in ev:
                k = e["k"]
                side = "PE" if sg > 0 else "CE"
                ts = -sg                                   # the trade's direction on fs
                f = lambda a: float(a[k]) if a[k] == a[k] else np.nan
                seg = fs[:k + 1]
                e.update(fam=fam, side=side, sg=sg, minute=k // 60, dte=int(D["dte"]), dte0=bool(D["dte0"]), em=em,
                         iv=float(D["iv"]),
                         m1200=ts * f(X["mom1200"]), m3600=ts * f(X["mom3600"]), m300=ts * f(X["mom300"]),
                         er1200=f(X["er1200"]), er3600=f(X["er3600"]),
                         drng=float(np.nanmax(seg) - np.nanmin(seg)), dopen=ts * float(fs[k] - fs[59]) if k >= 59 else np.nan)
                out.append(e)
    return out
