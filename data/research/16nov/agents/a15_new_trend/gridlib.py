"""gridlib: what a trade with the plain exit ladder (tbase) returns when it is bought at ANY minute of a session.

It is the yard-stick for every idea: an entry rule is only worth something if its trades beat trades bought at random
minutes of the same sessions (same hours, same exits), and in particular beat "buy the direction of the day so far at
a random minute". walk() mirrors apex.fastlab.play + tbase.Base._exit row for row (checked against the real play loop
in s03_grid.py): signal at row i, buy at the first live ask from row i+1 (lapses after 3 s), exit decision by the
ladder, sale at the first live bid after the decision.

    G = gridlib.build()         {day: dict(rows, ret[n, 2] (CE, PE), i_out[n, 2], mv_open[n], er_day[n], ...)}
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import slim  # noqa: E402
import tbase  # noqa: E402

N = 6 * 3600 + 15 * 60 + 1


def ema(x, tau=5.0):
    out = np.empty(len(x))
    a = 1.0 / tau
    prev = np.nan
    for i, v in enumerate(x):
        if v == v:
            prev = v if prev != prev else prev + a * (v - prev)
        out[i] = prev
    return out


class _Picker(tbase.Base):
    pass


def walk(L, fs, black, i, side, p=None, picker=None):
    """-> dict(i_in, i_out, K, e, x, ret, why, peak) or None when the buy is refused or lapses."""
    p = p or (tbase.PX if L.dte0 else tbase.PN)
    if black[i] or not fs[i] == fs[i]:
        return None
    pk_ = picker or _Picker()
    pk_.p = p
    k = pk_._pick(i, L, side)
    if k is None:
        return None
    j = L.col[(k, side)]
    a = None
    for r in range(i + 1, i + 5):
        if r >= N - 2:
            return None
        q = L.ask[r, j]
        if L.age[r, j] < 9e9 and q == q and q > 0:
            a = r
            break
    if a is None:
        return None
    e = float(L.ask[a, j])
    b0 = L.bid[a, j]
    pk0 = float(b0) if b0 == b0 else e
    flat = (15 * 60) if L.dte0 else (15 * 60 + 20)
    flat_row = int((flat - 555) * 60)
    r0 = a + 1
    r1 = min(N - 3, max(r0, min(a + p["hold"], flat_row)))
    rows = np.arange(r0, r1 + 1)
    b = L.bid[r0:r1 + 1, j].astype(float)
    pk = np.maximum(np.maximum.accumulate(np.where(np.isfinite(b), b, -np.inf)), pk0)
    g = pk / e - 1.0
    s = 1.0 if side == "CE" else -1.0
    f = s * fs[r0:r1 + 1]
    give = np.maximum.accumulate(f) - f
    with np.errstate(invalid="ignore"):
        c_sl = b <= e * (1.0 - p["sl"])
        c_gb = (g >= p["gb"]) & (b <= e * (1.0 + p["keep"] * g))
        c_be = (g >= p["be"]) & (b <= e)
    c_tr = give >= p["trail"]
    c_tm = (rows - a) >= p["hold"]
    c_ff = rows >= flat_row
    anyc = c_sl | c_gb | c_be | c_tr | c_tm | c_ff
    w = np.flatnonzero(anyc)
    if not len(w):
        return None                      # cannot happen before the forced flat; the day's last rows
    kx = int(w[0])
    why = ("TIME (forced flat)" if c_ff[kx] else "SL" if c_sl[kx] else "GIVEBACK" if c_gb[kx] else "BE" if c_be[kx]
           else "FWD_TRAIL" if c_tr[kx] else "TIME")
    rx = r0 + kx + 1
    while rx < N - 3 and not L.age[rx, j] < 9e9:
        rx += 1
    x = float(L.bid[rx, j])
    return dict(i_in=a, i_out=rx, i_dec=r0 + kx, K=float(k), side=side, e=e, x=x, ret=100.0 * (x / e - 1.0), why=why,
                peak=100.0 * (float(pk[kx]) / e - 1.0))


def build(days=None, m0=45, m1=331, sec=30, p_by=None):
    """the grid: a trade bought at second `sec` of every minute m0..m1-1 after 09:15, both sides."""
    out = {}
    for day in (days or slim.days()):
        D, L = slim.load(day)
        fs = ema(L.fwd)
        black = D["black"]
        p = (p_by or {}).get("expiry" if L.dte0 else "normal")
        rows = np.arange(m0, m1) * 60 + sec
        ret = np.full((len(rows), 2), np.nan)
        iout = np.full((len(rows), 2), -1)
        pk = _Picker()
        for n, i in enumerate(rows):
            for c, side in enumerate(("CE", "PE")):
                t = walk(L, fs, black, int(i), side, p, pk)
                if t is not None:
                    ret[n, c], iout[n, c] = t["ret"], t["i_out"]
        first = fs[np.isfinite(fs)][0]
        out[day] = dict(rows=rows, ret=ret, i_out=iout, mv_open=fs[rows] - first, fs=fs[rows], open=first, dte0=bool(L.dte0))
        del D, L
    return out
