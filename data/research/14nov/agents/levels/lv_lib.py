"""levels: shared helpers. Price levels in SPOT coordinates (the future minus the day's basis), causal only.

Levels for session d (all known before 09:15 of d, except the day open which is known at 09:15:59):
  pdh / pdl / pdc   prior session's high / low / close   (h4 1-minute future minus THAT session's basis)
  p5h / p5l         prior five sessions' high / low
  open              today's first-minute close
  round numbers     multiples of 100 (and 50)
The per-second forward on recorded sessions is the parity forward (spot + carry), so a causal offset
off = fs[59] - (first-minute future close - basis) puts the levels in the forward's own coordinates."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import lab1s
from apex import fastlab as FL
N = FL.N
_ORDER = None


def _order():
    global _ORDER
    if _ORDER is None:
        _ORDER = sorted(lab1s.meta().keys())
    return _ORDER


def levels(day, fs, rec=False):
    """dict of the session's prior levels in the forward's coordinates (fs), or None."""
    M = lab1s.meta()
    m = M.get(day)
    od = _order()
    k = od.index(day)
    if k < 5 or m is None:
        return None
    P = [M[od[k - j]] for j in range(1, 6)]
    sp = lambda q, a: np.asarray(q[a], float) - float(q["basis"])
    f59 = fs[59] if np.isfinite(fs[59]) else np.nan
    off = float(f59 - sp(m, "c")[0]) if np.isfinite(f59) else 0.0
    if not rec or not np.isfinite(off) or abs(off) > 60:
        off = 0.0          # same coordinates already off the recorded sessions
    L = dict(off=off,
             pdh=float(np.nanmax(sp(P[0], "h"))) + off, pdl=float(np.nanmin(sp(P[0], "l"))) + off, pdc=float(sp(P[0], "c")[-1]) + off,
             p5h=max(float(np.nanmax(sp(q, "h"))) for q in P) + off, p5l=min(float(np.nanmin(sp(q, "l"))) for q in P) + off,
             open=float(sp(m, "c")[0]) + off, em=float(m.get("em") or np.nan))
    return L


def round_near(x, step=100.0):
    return np.round(x / step) * step
