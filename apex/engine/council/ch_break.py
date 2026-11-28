"""Experimental breakout/rent entry port, repaired 17 Nov. Shadow observation only.
Requires explicit forward freshness; absent masks fail closed. Research results
from the original port do not certify this changed gap policy. Champion exits retained.
"""
from collections import deque

import numpy as np

from . import c20_9y as _y

A = dict(GAP=600, B=600, RVW=900, RVL=60, MINN=225, RENT=1.0)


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


class _ChBreakMixin:
    """the champion runs underneath (its state, its exits); the entry is the rule in the module's docstring."""
    NAME = "CH-BREAK"

    def _a_reset(self, D):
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

    # ---- rolling readings, one row at a time (rows the adapter skipped while a fill was pending are caught up) ----
    def _a_fold(self, i, D):
        fs = self.fs
        fresh = getattr(D, "fwd_fresh", None)
        for r in range(self._a_row + 1, i + 1):
            x = fs[r]
            if fresh is not None and fresh[r] and np.isfinite(x):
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
        self._a_row = max(self._a_row, i)

    def _a_rv(self, i):
        """the forward's realised variance per trading minute over the last RVW s (None: too few rows, or a gap in it)."""
        if not self._a_seen or len(self._a_sq) < int(A["MINN"]) or i - self._a_bad < int(A["RVW"]) + int(A["RVL"]):
            return None
        return max(self._a_sqsum, 0.0) / len(self._a_sq)

    def _a_break(self, i, sg):
        hi, lo = self._a_ext.at(i)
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
        if not self._a_break(i, sg):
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

    def on_second(self, i, D, pos):
        sig = super().on_second(i, D, pos)               # the champion: its own state and, while holding, its exits
        if getattr(self, "_a_day", None) != D.day:
            self._a_reset(D)
        self._a_fold(i, D)
        edge = None
        if getattr(D, "fwd_fresh", None) is not None and D.fwd_fresh[i] and np.isfinite(self.fs[i]):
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


class Strategy(_ChBreakMixin, _y.Strategy):
    pass
