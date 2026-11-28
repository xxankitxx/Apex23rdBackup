"""a17_books: NEW entry books whose trigger reads the OPTION, not only the index (16 Nov 2026, agent a17_new_vol).

Shadow candidates, written as the thrust / fade books are (apex/engine/council/thr_d1.py): a mix-in over c20_9y, so
the contract choice (|delta| >= 0.52, nearest 0.52 on a normal day, 0.65 on an expiry day) and EVERY exit are the
champion's own, unchanged; only the entry is new. The champion's own pullback entry is not taken by these books.
Every rule reads rows <= i only; nothing is precomputed over the day, so the same class runs in the engine.

  ChBreak       "cheap against delivered movement" + a direction signal (charter idea 1)
                BUY the side of a new 10-minute high / low of the smoothed forward WHEN the option the picker would buy
                has gamma rent >= 1:   0.5 x gamma x RV / |theta| >= 1
                (RV = the forward's realised variance per trading minute over the last 15 minutes, from 60-second
                changes; theta per trading minute. Above 1 the movement of the last 15 minutes paid more than the
                option's time decay cost: implied volatility is low against what the index is delivering.)
  ChBreakQuiet  ChBreak, but only while the last 20 minutes hold NO move of 40 points (the size that arms the
                champion's own pullback entry): the breakouts the main family never trades.
  RmNet         the required-move test (charter idea 4)
                BUY when the forward's net move over the last 10 minutes, in the trade's direction, is at least the
                move the option needs to show +10 % at the bid after 10 minutes of theta:
                    need = 0.10 x ask + (ask - bid) + 10 x |theta|;   required = (-|delta| + sqrt(delta^2 + 2 gamma need)) / gamma
  StraddleTurn  the at-the-money straddle turning up (charter idea 2)
                BUY the side of a new 10-minute high / low WHEN the straddle (call + put mid at the two strikes round
                the forward, interpolated, 30-s mean) stands 2 % or more above its low of the last 30 minutes and that
                low is at least 2 minutes old.
  GammaRange    a gamma-rich option when the index leaves a range (charter idea 3)
                From 12:30, when at most one session is left before expiry and the option gains 0.03 of delta on a
                25-point move (gamma x 25 >= 0.03): BUY the side on which the forward leaves its previous 30-minute range.

A signal is the first second of a stretch where the conditions hold, at most one per side per 10 minutes, counted
whether or not the book could take it (as the thrust books). Research results: out_s14_*.txt in this folder
(s13_play.py plays the classes with lab.play_class, s14_final.py makes the table). On the 12 discovery sessions none
of them added to the live account when pooled behind the c20 books: they are shadow material, not pool material.
"""
import math
import os
import sys
from collections import deque

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
if _ROOT not in sys.path:                               # run from the research folder: make the engine importable
    sys.path.insert(0, _ROOT)

from apex.engine.council import c20_9y as _y
from apex.engine.council.thr_d1 import days_to_expiry

A = dict(GAP=600, B=600, RVW=900, RVL=60, MINN=225, RENT=1.0, QUIET=40.0, QUIET_W=1200,
         RM_W=600, RM_TGT=0.10, RM_MIN=10.0, RM_K=1.0,
         ST_UP=2.0, ST_W=1800, ST_AGE=120, ST_AVG=30,
         GR_W=1800, GR_GAM=0.03, GR_T=750.0, GR_DTE=1)


class _RollExt:
    """highest / lowest value of the previous W rows (the current row excluded), fed one row at a time."""

    def __init__(self, W):
        self.W = W
        self.qmax, self.qmin = deque(), deque()
        self.n = 0

    def push(self, r, x):
        """row r's value becomes part of the window used from row r + 1 on."""
        if x == x:
            while self.qmax and self.qmax[-1][1] <= x:
                self.qmax.pop()
            self.qmax.append((r, x))
            while self.qmin and self.qmin[-1][1] >= x:
                self.qmin.pop()
            self.qmin.append((r, x))

    def at(self, i):
        while self.qmax and self.qmax[0][0] < i - self.W:
            self.qmax.popleft()
        while self.qmin and self.qmin[0][0] < i - self.W:
            self.qmin.popleft()
        if not self.qmax or not self.qmin:
            return None, None
        return self.qmax[0][1], self.qmin[0][1]


class _A17Mixin:
    """the shared frame: the champion runs underneath (its state, its exits), the subclass gives _a_on(i, D, side, sg)."""
    NAME = "A17"

    def _a_reset(self, D):
        self.a_dte = days_to_expiry(D.day, D.expiry)     # raises on a bad expiry: the marker below stays unset
        self._a_day = D.day
        self._a_prev = {"CE": False, "PE": False}
        self._a_last = {"CE": -10 ** 9, "PE": -10 ** 9}
        self._a_row = -1                                 # the last row folded into the rolling readings
        self._a_ext = _RollExt(int(A["B"]))              # the previous 10 minutes' high / low of the smoothed forward
        self._a_sq = deque()                             # (row, squared 60-s change) of the last RVW seconds
        self._a_sqsum = 0.0
        self._a_bad = -10 ** 9                           # the last row with no forward (a feed gap)
        self._a_seen = False                             # a forward has been seen today (rows before it are no gap)
        self.a_log = []                                  # (row, side, value, taken)
        self._a_why = ""
        self._a_more_reset(D)

    def _a_more_reset(self, D):
        pass

    # ---- rolling readings, one row at a time (rows the adapter skipped while a fill was pending are caught up) ----
    def _a_fold(self, i, D):
        fs = self.fs
        for r in range(self._a_row + 1, i + 1):
            x = fs[r]
            if np.isfinite(x):
                self._a_seen = True
            elif self._a_seen:                           # a missing forward AFTER the session's first one: a feed gap
                self._a_bad = r
            if r > 0:
                self._a_ext.push(r - 1, float(fs[r - 1]) if np.isfinite(fs[r - 1]) else float("nan"))
            L = int(A["RVL"])
            if r >= L and np.isfinite(x) and np.isfinite(fs[r - L]):
                d = float(x - fs[r - L])
                self._a_sq.append((r, d * d))
                self._a_sqsum += d * d
            while self._a_sq and self._a_sq[0][0] <= r - int(A["RVW"]):
                self._a_sqsum -= self._a_sq.popleft()[1]
            self._a_more_fold(r, D)
        self._a_row = max(self._a_row, i)

    def _a_more_fold(self, r, D):
        pass

    def _a_rv(self, i):
        """the forward's realised variance per trading minute over the last RVW s (None: too few rows, or a gap in it)."""
        if len(self._a_sq) < int(A["MINN"]) or i - self._a_bad < int(A["RVW"]) + int(A["RVL"]):
            return None
        return max(self._a_sqsum, 0.0) / len(self._a_sq)

    def _a_break(self, i, sg, ext=None):
        hi, lo = (ext or self._a_ext).at(i)
        f = self.fs[i]
        if hi is None or not np.isfinite(f):
            return False
        return f > hi if sg > 0 else f < lo

    def _a_opt(self, i, D, side):
        """(ask, bid, |delta|, gamma, |theta| per trading minute) of the contract the champion's picker would buy."""
        p = self.p
        k = self._pick(i, D, side, 40.0, p["hold"] / 60.0 * 0.5)
        if k is None:
            return None
        j = D.col.get((int(k), side))
        if j is None:
            return None
        v = [float(D.ask[i, j]), float(D.bid[i, j]), abs(float(D.delta[i, j])), float(D.gamma[i, j]), abs(float(D.theta[i, j]))]
        if not all(np.isfinite(x) for x in v) or v[0] <= 0 or v[1] <= 0 or v[3] <= 0 or v[4] <= 0:
            return None
        return v

    def _a_on(self, i, D, side, sg):
        raise NotImplementedError

    def on_second(self, i, D, pos):
        sig = super().on_second(i, D, pos)               # the champion: its own state and, while holding, its exits
        if getattr(self, "_a_day", None) != D.day:
            self._a_reset(D)
        self._a_fold(i, D)
        edge = None
        if np.isfinite(self.fs[i]):
            for side, sg in (("CE", 1.0), ("PE", -1.0)):
                on = bool(self._a_on(i, D, side, sg))
                if on and not self._a_prev[side] and i - self._a_last[side] >= A["GAP"]:
                    self._a_last[side] = i
                    edge = side
                self._a_prev[side] = on
        if pos is not None:
            if edge is not None:
                self.a_log.append((int(i), edge, self._a_why, False))
            return sig
        if edge is None:
            return None                                  # the champion's own pullback entry is not this book's
        p = self.p
        k = None
        if p["t0"] <= D.hm[i] < p["t1"] and i - self.last_exit >= p["cool"]:
            k = self._pick(i, D, edge, 40.0, p["hold"] / 60.0 * 0.5)
        self.a_log.append((int(i), edge, self._a_why, k is not None))
        if k is None:
            return None
        self.best = None
        self._buy_v = 40.0
        return ("BUY", k, edge, f"{self.NAME} {self._a_why}")


# ── idea 1: cheap against delivered movement + a new 10-minute high / low ───────────────────────────────────────────
class _ChMixin(_A17Mixin):
    NAME = "CH-BREAK"
    QUIET = None

    def _a_on(self, i, D, side, sg):
        if not self._a_break(i, sg):
            return False
        if self.QUIET is not None:
            W = int(A["QUIET_W"])
            if i < W or not np.isfinite(self.fs[i - W]) or abs(float(self.fs[i] - self.fs[i - W])) >= self.QUIET:
                return False
        rv = self._a_rv(i)
        if rv is None:
            return False
        o = self._a_opt(i, D, side)
        if o is None:
            return False
        rent = 0.5 * o[3] * rv / o[4]
        if rent < A["RENT"]:
            return False
        self._a_why = f"new 10-min {'high' if sg > 0 else 'low'}, gamma rent {rent:.2f}"
        return True


class ChBreak(_ChMixin, _y.Strategy):
    pass


class ChBreakQuiet(_ChMixin, _y.Strategy):
    NAME = "CH-QUIET"
    QUIET = A["QUIET"]


# ── idea 4: the required-move test ──────────────────────────────────────────────────────────────────────────────────
def required_move(ask, bid, delta, gamma, theta, tgt=None, mins=None):
    """index points the option needs to show +tgt at the BID after `mins` trading minutes of theta (delta-gamma)."""
    tgt = A["RM_TGT"] if tgt is None else tgt
    mins = A["RM_MIN"] if mins is None else mins
    need = tgt * ask + (ask - bid) + mins * abs(theta)
    return (-abs(delta) + math.sqrt(delta * delta + 2.0 * gamma * need)) / gamma


class _RmMixin(_A17Mixin):
    NAME = "REQ-MOVE"

    def _a_on(self, i, D, side, sg):
        W = int(A["RM_W"])
        if i < W or not np.isfinite(self.fs[i - W]) or i - self._a_bad < W:
            return False
        mv = sg * float(self.fs[i] - self.fs[i - W])
        if mv < 5.0:                                     # under 5 points no option here can pass: skip the picker
            return False
        o = self._a_opt(i, D, side)
        if o is None:
            return False
        req = required_move(o[0], o[1], o[2], o[3], o[4])
        if mv < A["RM_K"] * req:
            return False
        self._a_why = f"10-min move {mv:+.0f} >= required {req:.0f}"
        return True


class RmNet(_RmMixin, _y.Strategy):
    pass


# ── idea 2: the at-the-money straddle turning up, in the direction of the index's break ─────────────────────────────
class _StMixin(_A17Mixin):
    NAME = "STRADDLE-TURN"

    def _a_more_reset(self, D):
        self._st_raw = deque()                           # (row, straddle) of the last ST_AVG seconds
        self._st_min = deque()                           # monotonic: (row, 30-s mean) for the low of the last ST_W s
        self._st_now = None
        self._st_ks = None

    def _a_more_fold(self, r, D):
        f = self.fs[r]
        s = float("nan")
        if np.isfinite(f) and len(D.K):
            if self._st_ks is None or len(self._st_ks) * 2 != len(D.K):
                self._st_ks = np.unique(D.K)
            ks = self._st_ks
            a = int(np.clip(np.searchsorted(ks, f) - 1, 0, len(ks) - 2))
            v = []
            for k in (ks[a], ks[a + 1]):
                jc, jp = D.col.get((int(k), "CE")), D.col.get((int(k), "PE"))
                c = float(D.mid[r, jc]) if jc is not None else float("nan")
                q = float(D.mid[r, jp]) if jp is not None else float("nan")
                v.append(c + q)
            u = min(max((f - ks[a]) / (ks[a + 1] - ks[a]), 0.0), 1.0)
            s = v[0] * (1 - u) + v[1] * u
            if s != s:
                s = v[0] if v[0] == v[0] else v[1]
        if s == s:
            self._st_raw.append((r, s))
        while self._st_raw and self._st_raw[0][0] <= r - int(A["ST_AVG"]):
            self._st_raw.popleft()
        if len(self._st_raw) >= 5:
            m = sum(x[1] for x in self._st_raw) / len(self._st_raw)
            self._st_now = m
            while self._st_min and self._st_min[-1][1] >= m:
                self._st_min.pop()
            self._st_min.append((r, m))
        else:
            self._st_now = None
        while self._st_min and self._st_min[0][0] <= r - int(A["ST_W"]):
            self._st_min.popleft()

    def _a_on(self, i, D, side, sg):
        if not self._a_break(i, sg) or self._st_now is None or not self._st_min or i < int(A["ST_W"]) // 4:
            return False
        r0, lo = self._st_min[0]
        up = 100.0 * (self._st_now / lo - 1.0)
        if up < A["ST_UP"] or i - r0 < A["ST_AGE"]:
            return False
        self._a_why = f"new 10-min {'high' if sg > 0 else 'low'}, straddle {up:+.1f} % off its 30-min low"
        return True


class StraddleTurn(_StMixin, _y.Strategy):
    pass


# ── idea 3: a gamma-rich option when the index leaves its 30-minute range, near expiry, afternoon ────────────────────
class _GrMixin(_A17Mixin):
    NAME = "GAMMA-RANGE"

    def _a_more_reset(self, D):
        self._gr_ext = _RollExt(int(A["GR_W"]))

    def _a_more_fold(self, r, D):
        if r > 0:
            x = self.fs[r - 1]
            self._gr_ext.push(r - 1, float(x) if np.isfinite(x) else float("nan"))

    def _a_on(self, i, D, side, sg):
        if self.a_dte > A["GR_DTE"] or D.hm[i] < A["GR_T"] or i < int(A["GR_W"]) // 4:
            return False
        if not self._a_break(i, sg, self._gr_ext):
            return False
        o = self._a_opt(i, D, side)
        if o is None or o[3] * 25.0 < A["GR_GAM"]:
            return False
        self._a_why = f"left the 30-min range {'up' if sg > 0 else 'down'}, gamma x 25 = {o[3] * 25.0:.3f}"
        return True


class GammaRange(_GrMixin, _y.Strategy):
    pass


BOOKS = {"ch_break": ChBreak, "ch_quiet": ChBreakQuiet, "rm_net": RmNet, "st_turn": StraddleTurn, "gr_range": GammaRange}
