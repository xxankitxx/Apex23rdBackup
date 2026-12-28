"""rev_fbreak: the failed break of the DAY's high or low, a reversal entry on normal days. SHADOW book added on
16 Nov 2026 (docs/65).

The class of data/research/16nov/agents/a16_new_revert/rev_fbreak.py (class Strategy, on the bases FailedBreak and
RevBase of rev_ideas.py), ported as one self-contained class with only the parts that class uses. Evidence, as the
source file states it: "the one reversal entry of agent a16_new_revert that is worth a SHADOW book (it does NOT clear
the 16 Nov bar for the live pool: too few trades on the discovery sessions; see REPORT.md)". (No REPORT.md is in that
folder; the numbers here are this port's own run.) The fast simulator on the 12 discovery sessions it holds (19 Oct to
13 Nov 2026; 8 normal, 4 expiry): 6 trades on 4 normal days, 4 winners, the trades sum to +39.7 %, the four days to
-3.7, +9.4, -1.3 and +36.6 %; no trade on an expiry day. In-sample and few: a lead, not an edge.

Rule (normal days only; buy only; one position). f = the parity forward smoothed over 5 s (f += (fwd - f) / 5):

  yes/no 1  the day's high (low) of f had stood for at least 20 minutes
  yes/no 2  f then went above (below) it, by at least 3 and at most 30 points
  yes/no 3  within 15 minutes of the break f is back inside the old high (low) by 3 points
            ->  buy a PUT after a failed high, a CALL after a failed low
  entry     only on the second the signal completes, from 10:00 to 14:30, at least 300 s after this class last
            answered SELL, at most 6 buys a day (a buy the engine refuses or cannot fill still counts)
  strike    among ATM +/- 3 strikes of 50: |delta| >= 0.52 and nearest 0.52, quote at most 5 s old, bid-ask spread at
            most 2 % of the mid; no such strike, no trade
  exits     bid <= entry - 13 %; bid >= entry + 20 %; 40 minutes held (texts SL, TP, TIME); the adapter's forced
            flat at 15:20 above all
  expiry    on the expiry day of the nearest weekly the book never buys (it keeps its levels and answers nothing)

Every rule reads rows <= i only. A second the book is not stepped (its own fill is pending, or the engine missed the
second) is caught up from D on the next step, as c20_9x "catch" does; a signal that completes on such a second is not
taken, as in the research class.

One line differs from the research class, for the live engine: the row of the day's first forward is recorded as the
row its level was made (the research leaves 0 = 09:15:00). With the first forward before 09:25 no trade can differ (a
break that only the 09:15 count calls mature starts before 09:45 and is over before 10:00, the first entry second); it
is 09:15:00 to 09:15:02 on every recorded session, where the trades of the two classes are identical. Started inside
a session (a restart), the research line calls the first forward it sees a level 20 minutes old and trades its first
wiggle: on the 8 recorded normal sessions started at 10:00, 10:45, 11:45, 12:45 and 13:45 it signalled a buy within
20 minutes of 29 of the 40 starts, this class of none. Still true after a restart: the "day's" high and low are those
seen since the restart, and the day's buys and the 300 s after a SELL are counted afresh.
"""
import numpy as np


class Strategy:
    NAME = "FBRK"
    T0, T1 = 45 * 60, 315 * 60            # entries from 10:00 to 14:30 (rows since 09:15)
    TAU = 5.0                             # smoothing of the forward, seconds
    MATURE = 20 * 60                      # the level had stood this long before the break
    MINX, MAXX = 3.0, 30.0                # the break went at least / at most this far beyond the level (points)
    BACK = 3.0                            # back inside the level by this much
    NMAX = 15 * 60                        # ... within this long after the break
    SL, TP, HOLD = 0.13, 0.20, 40 * 60    # premium stop, premium target, time limit
    COOL, MAX_TRADES = 300, 6             # s after an exit; entries a day
    DT, DMIN, SPREAD_MAX = 0.52, 0.52, 0.02
    p = {"sl": SL, "hold": HOLD}          # display only: the adapter's dashboard band (Adapter._rules) reads the stop
    #                                       and the clock from here; no rule of this class reads it

    def __init__(self):
        self.day = None

    # ------------------------------------------------------------------ state
    def _reset(self, D):
        self.day = D.day
        self.fs = np.full(len(D.fwd), np.nan)   # the smoothed forward, row by row
        self.last = -1
        self.f = None                     # smoothed forward now
        self.f0 = None                    # the day's first smoothed forward
        self.hi = self.lo = None          # the day's high and low of f, before the row being read
        self.hi_i = self.lo_i = 0         # the rows they were made
        self.ep = {+1: None, -1: None}    # up-break / down-break episode: [level, break row, extreme]
        self.ev = None                    # (row, side, why) of a signal completed on that row
        self.last_exit = -10 ** 9
        self.n_tr = 0
        self.log = []                     # (day, row, side, why, "BUY" | "clock" | "no strike")

    def _row(self, r, D):
        x = float(D.fwd[r])
        if x == x:
            self.f = x if self.f is None else self.f + (x - self.f) / self.TAU
        f = self.f
        if f is None:
            return
        self.fs[r] = f
        if self.f0 is None:
            self.f0 = f
            self.hi = self.lo = f
            self.hi_i = self.lo_i = r     # the one line that differs from the research class (docstring)
        self._tick(r, f)                  # the episodes see the OLD day high / low first
        if f > self.hi:
            self.hi, self.hi_i = f, r
        if f < self.lo:
            self.lo, self.lo_i = f, r

    def _tick(self, r, f):
        for sg in (+1, -1):
            ep = self.ep[sg]
            if ep is None:
                lvl, lvl_i = (self.hi, self.hi_i) if sg > 0 else (self.lo, self.lo_i)
                if sg * (f - lvl) > 0 and r - lvl_i >= self.MATURE:
                    self.ep[sg] = [lvl, r, f]
                continue
            if sg * (f - ep[2]) > 0:
                ep[2] = f
            if r - ep[1] > self.NMAX or sg * (ep[2] - ep[0]) > self.MAXX:
                self.ep[sg] = None         # it held, or it ran: not a failed break
            elif sg * (f - ep[0]) <= -self.BACK:
                if sg * (ep[2] - ep[0]) >= self.MINX:
                    self.ev = (r, "PE" if sg > 0 else "CE",
                               f"{'high' if sg > 0 else 'low'} {ep[0]:.0f} broken by {abs(ep[2] - ep[0]):.0f}, "
                               f"back inside in {r - ep[1]} s")
                self.ep[sg] = None

    # ------------------------------------------------------------------ strike
    def _pick(self, i, D, side):
        k0 = D.atm(i)
        if k0 != k0:
            return None
        best = None
        for q in range(-3, 4):
            k = int(k0 + 50 * q)
            j = D.col.get((k, side))
            if j is None:
                continue
            a, b = float(D.ask[i, j]), float(D.bid[i, j])
            if not (a == a and b == b and b > 0 and a >= b) or float(D.age[i, j]) > 5:
                continue
            dl = abs(float(D.delta[i, j]))
            if not (dl == dl) or dl < self.DMIN:
                continue
            if (a - b) / (0.5 * (a + b)) > self.SPREAD_MAX:
                continue
            d = abs(dl - self.DT)
            if best is None or d < best[0]:
                best = (d, k)
        return None if best is None else best[1]

    # ------------------------------------------------------------------ per second
    def on_second(self, i, D, pos):
        if self.day != D.day:
            self._reset(D)
        for r in range(self.last + 1, i + 1):
            self._row(r, D)
        self.last = i
        if D.dte0:                         # normal days only
            return None
        if pos is not None:
            return self._exit(i, D, pos)
        ev, self.ev = self.ev, None        # consumed when read
        if ev is None or ev[0] != i:
            return None
        side, why = ev[1], ev[2]
        ok = self.T0 <= i <= self.T1 and i - self.last_exit >= self.COOL and self.n_tr < self.MAX_TRADES
        k = self._pick(i, D, side) if ok else None
        self.log.append((D.day, int(i), side, why, "clock" if not ok else ("no strike" if k is None else "BUY")))
        if k is None:
            return None
        self.n_tr += 1
        return ("BUY", k, side, f"{self.NAME} {why}")

    def _exit(self, i, D, pos):
        b = float(D.bid[i, pos["j"]])
        if not (b == b):
            return None
        e = float(pos["entry"])
        why = None
        if b <= e * (1.0 - self.SL):
            why = "SL"
        elif b >= e * (1.0 + self.TP):
            why = "TP"
        elif i - pos["i_in"] >= self.HOLD:
            why = "TIME"
        if why:
            self.last_exit = i
            return ("SELL", why)
        return None
