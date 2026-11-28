"""ch_break: a new 10-minute high or low of the smoothed forward, bought only while the option is cheap against the
movement actually delivered. A SHADOW book, added on 16 Nov 2026 (docs/65).

A new entry over the champion (agent a17_new_vol, 16 Nov 2026). This file is the research class ChBreak
(BOOKS["ch_break"]) of data/research/16nov/agents/a17_new_vol/a17_books.py moved into the engine with no decision
changed; what differs is listed under PORT below. It is a mix-in over c20_9y, as the thrust books are (thr_d1.py): the
champion runs underneath every second, so the contract choice and EVERY exit are the champion's own, unchanged: while
holding, this class IS c20_9y. The champion's own pullback entry is NOT taken by this book.

THE RULE
  fs     = the champion's smoothed forward (the parity forward through a 5-second EMA)
  break  = fs is above the highest (a CALL) or below the lowest (a PUT) fs of the previous 600 seconds, the current
           second excluded (early in the session the window holds only the seconds since the first forward)
  RV     = the forward's realised variance per trading minute: the mean of the squared 60-second changes of fs over
           the last 900 seconds (one change a second; at least 225 of them, and no second without a forward in the
           last 960 seconds once the session's first forward has been seen)
  rent   = 0.5 x gamma x RV / |theta|  of the contract the champion's picker would buy on that side this second
           (its ask, bid, gamma and |theta| all above 0; theta per trading minute, the engine's unit)
  on     = break and rent >= 1: the movement of the last 15 minutes paid more than the option's time decay cost, so
           implied volatility is low against what the index is delivering.
  A SIGNAL is the first second of a stretch where `on` holds, at most one per side per 600 seconds, counted whether or
  not the book could take it (as the thrust books). BUY on a signal when flat, inside the champion's entry hours
  (09:16 to 15:00, to 14:40 on expiry day) and 60 seconds or more after the last exit.
STRIKE  the champion's picker: |delta| >= 0.52, live ask (age <= 5 s), the at-the-money strike +-3; nearest 0.52 on a
        normal day, round 0.65 on expiry day (c20_9x's tie-breaker).
EXITS   c20_9y's, unchanged and checked by c20_9y's own code: premium stop -15 %, the forward trail, the premium
        floors, the clock (90 minutes, 15 on expiry day), on expiry day the premium trail; the adapter forces flat at
        15:20 (15:00 on expiry day).
NOT APPLIED to this entry: the champion's entry vetoes (a stale forward, the expiry-day IV shock, IV_RICH, OI_WALL,
the rent test after a loss). They sit in the champion's own entry path, which this book does not use.
It trades on both day types (normal and expiry). Every rule reads rows <= i only; nothing is precomputed over the day.

EVIDENCE (fastlab, real per-second quotes, buy at the ask and sell at the bid one second later; the 12 discovery
sessions, 19 Oct - 13 Nov 2026; out_s14_main.txt and out_s08_a.txt in the research folder): 48 trades on 11 sessions,
21 winners, day results sum to +232.1 %, +161.3 % without the best day. In the grid study that came before the class
(47 trades with the gate) the same trigger without the option-cheapness gate, i.e. the breakouts the gate refuses
(rent < 1, 152 trades), made +0.6 % a trade against +5.7 % with it. Pooled behind the live account it adds NOTHING
(-28.5 % against the live account, better on 4 sessions, worse on 6), because its winners are moves the main family is
already riding: the 10 trades entered while the live account held a trade made +207.3 %, the 38 entered while it was
flat +59.7 % (+1.6 % a trade). Twelve sessions, and the other thresholds and windows were tried on the same twelve.
A shadow, not a pool member.

PORT (16 Nov 2026). Checked with data/research/16nov/lab.py, the module by its name and the research class loaded
from its own file, both played on the same LiveDay of each session: the same 48 trades, every field of every trade,
on each of the 12 discovery sessions; on 19 and 21 Oct also the same answer every second, on 21 Oct the same signal
log. With every array of the day wrapped so that a read past the current row raises, the module (c20_9y under it
included) played 19 and 21 Oct without one such read. Changed against the research file, none of it read by a
decision of ChBreak:
  * one mix-in instead of two (_A17Mixin + _ChMixin) and only ChBreak's part of the file: the other classes (the quiet
    variant, the required-move, straddle and gamma-range books), their parameters, the two empty hooks they fill
    (_a_more_reset, _a_more_fold), the `ext` argument of _a_break and the QUIET branch of _a_on (off in ChBreak) are
    not here;
  * the research file's sys.path lines are gone; c20_9y and thr_d1.days_to_expiry are imported from this package.
Kept as it was: a_dte is worked out at the day's first call and read by nothing here. With an expiry that is not a
date (the engine's "" when it has no option list) that call raises every second, after the champion has run, so the
book does nothing that day, the champion's own SELL of a held trade included (the adapter's forced flat still works).
The thrust books do the same.
Cost of on_second, timed on the same seconds as c20_9y with the same position (21 Oct and 19 Oct, 16 Nov, a machine
running about ten times slower than usual): the mix-in adds a quarter to a third to c20_9y's median. On the 8 to 9 %
of seconds with a new 10-minute high or low the picker and the rent are worked out (holding or not) and the call
takes about twice c20_9y's (1.8 and 2.4 times).
NOT TESTED by the fast simulator, which starts every session at 09:15, never restarts, fills in one second and
computes its own Greeks:
  * the engine starting or restarting inside the session. The state is in memory only. After a restart the champion's
    fs starts at the first forward seen; the first call walks the empty rows since 09:15 once (about as long again as
    c20_9y's own first call); there is no signal for about the first 285 seconds (225 changes of 60 s); the
    "10-minute" high and low are those since the restart until 600 seconds have passed; the 600-second gap per side
    is forgotten, so a signal given before the restart can be given again.
  * a fill that takes more than one second. The strategy is not stepped while its own order waits (Adapter.step); the
    rolling readings are caught up afterwards from the champion's bridged fs, but the first second of a stretch that
    falls in those seconds is not seen as a signal.
  * the engine's Greeks. The gate is a ratio of the live gamma and theta_min, which the engine rounds to 5 and 4
    decimals (delta to 3); the fast simulator's are not rounded, and 8 of the 48 entries were taken at a rent of 1.02
    or less. With the engine's rounding put on the simulator's Greeks, 21 Oct gained a ninth trade (13:57, rent 1.00,
    -9 %: the day +45.6 % for +60.2 %) and its 14:53 entry came a second later; 4 Nov kept its nine trades, one
    entered 18 seconds sooner and one sold a second later (the day -9.3 % for -9.9 %); 19 Oct did not change. The
    other nine sessions were not tried.
"""
from collections import deque

import numpy as np

from . import c20_9y as _y
from .thr_d1 import days_to_expiry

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
        self._a_row = max(self._a_row, i)

    def _a_rv(self, i):
        """the forward's realised variance per trading minute over the last RVW s (None: too few rows, or a gap in it)."""
        if len(self._a_sq) < int(A["MINN"]) or i - self._a_bad < int(A["RVW"]) + int(A["RVL"]):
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


class Strategy(_ChBreakMixin, _y.Strategy):
    pass
