"""squeeze agent library (my folder only): causal volatility-squeeze features and events.

A squeeze box at second i = the trailing W-second high / low of the smoothed forward (rows i-W .. i-1, the current row
excluded, from lab1s.feats_full). Its width is normalised two ways:
  zr  = width / (em * sqrt(W / 22500))      against the day's one-sigma move (prior information)
  zrv = width / (sig * sqrt(W))             against the session's own trailing realised volatility (Bollinger-style)
Brownian range ~ 1.6 sigma sqrt(W), so zr ~ 1.6 is a "normal" box and well under 1 is a compressed one.

Events (every one reads rows <= i only):
  brk   the first second the forward leaves a compressed box by buf points (direction = the break)
  ext   after a brk, the forward extends to box edge + xf * width within xwin seconds (expansion confirmed)
  fmid  after a brk, the forward falls back through the box middle within fwin seconds (a failed break: fade it)
  flo   after a brk, the forward falls through the OTHER side of the box within fwin seconds (full reversal)
"""
import numpy as np, pandas as pd
from apex import fastlab as FL

N = FL.N
DAY_S = 22500.0


def sigma_ps(fs, L=3600):
    """trailing per-second sigma of the forward from 15-second changes over the last L seconds (rows <= i)."""
    d = FL.lagdiff(fs, 15)
    q = np.where(np.isfinite(d), d * d, 0.0)
    ok = np.isfinite(d).astype(float)
    S = FL.roll_sum(q, L); n = FL.roll_sum(ok, L)
    with np.errstate(all="ignore"):
        s = np.sqrt(S / (np.maximum(n, 1.0) * 15.0))
    s[n < 300] = np.nan
    return s


def boxes(ctx, W):
    D, X = ctx["D"], ctx["X"]
    em = ctx["meta"]["em"]
    hi, lo, rng = X[f"hi{W}"], X[f"lo{W}"], X[f"rng{W}"]
    with np.errstate(all="ignore"):
        zr = rng / (em * np.sqrt(W / DAY_S)) if em else np.full(N, np.nan)
    return hi, lo, rng, zr


def first_edges(m, gap):
    w = np.flatnonzero(m & ~np.r_[False, m[:-1]])
    out = []; last = -10 ** 9
    for i in w:
        if i - last >= gap:
            out.append(int(i)); last = i
    return out


def break_events(ctx, W, zmax, buf=2.0, gap=300, zrv_max=None, sig=None, t_from=None):
    """[(i, side, hi_b, lo_b, zr, zrv)] first break of a compressed W-s box."""
    D = ctx["D"]; fs = D["fs"]
    hi, lo, rng, zr = boxes(ctx, W)
    if sig is None:
        sig = sigma_ps(fs)
    with np.errstate(all="ignore"):
        zrv = rng / (sig * np.sqrt(W))
        sq = zr <= zmax
        if zrv_max is not None:
            sq &= zrv <= zrv_max
    # the box is frozen at the first second the forward pokes out of it (a new W-s extreme); the break is the first
    # second it then clears that frozen edge by buf points within 300 s, before falling back buf points inside.
    out = []
    t0 = max(W, t_from or 0)
    for sg, side in ((1.0, "CE"), (-1.0, "PE")):
        edge = hi if sg > 0 else lo
        cand = None; last = -10 ** 9
        for i in range(t0, N):
            f = fs[i]
            if f != f:
                continue
            if cand is None:
                e = edge[i]
                if e == e and sg * (f - e) > 0 and sq[i] and i - last >= gap:
                    cand = (float(hi[i]), float(lo[i]), float(zr[i]), float(zrv[i]), i)
            else:
                eb = cand[0] if sg > 0 else cand[1]
                if sg * (f - eb) >= buf:
                    out.append((i, side, cand[0], cand[1], cand[2], cand[3]))
                    last = i; cand = None
                elif sg * (f - eb) < -buf or i - cand[4] > 300:
                    cand = None
    return sorted(out)


def follow_events(ctx, brks, fwin=900, xwin=300, xf=0.5, buf=2.0):
    """for each break: the ext / fmid / flo follow-ups. Returns [(i, side, kind, i_brk)]."""
    fs = ctx["D"]["fs"]
    out = []
    for (i, side, hb, lb, zr, zrv) in brks:
        up = side == "CE"; w = hb - lb; mid = 0.5 * (hb + lb)
        j1 = min(N - 1, i + max(fwin, xwin))
        seg = fs[i + 1:j1 + 1]
        k = np.arange(1, len(seg) + 1)
        with np.errstate(invalid="ignore"):
            if up:
                ext = (seg >= hb + xf * w) & (k <= xwin)
                fm = (seg < mid) & (k <= fwin); fl = (seg < lb - buf) & (k <= fwin)
            else:
                ext = (seg <= lb - xf * w) & (k <= xwin)
                fm = (seg > mid) & (k <= fwin); fl = (seg > hb + buf) & (k <= fwin)
        opp = "PE" if up else "CE"
        a = np.flatnonzero(ext)
        b = np.flatnonzero(fm)
        c = np.flatnonzero(fl)
        # an expansion counts only if it came before any failure through the middle
        if len(a) and (not len(b) or a[0] < b[0]):
            out.append((i + 1 + int(a[0]), side, "ext", i))
        if len(b) and (not len(a) or b[0] < a[0]):
            out.append((i + 1 + int(b[0]), opp, "fmid", i))
        if len(c) and (not len(a) or c[0] < a[0]):
            out.append((i + 1 + int(c[0]), opp, "flo", i))
    return out


def m_row(M, i):
    """index of the last minute row of M known at second i (M.i <= i), or None."""
    if M is None:
        return None
    ii = M["i"].to_numpy()
    k = int(np.searchsorted(ii, i, side="right")) - 1
    return k if k >= 0 else None
