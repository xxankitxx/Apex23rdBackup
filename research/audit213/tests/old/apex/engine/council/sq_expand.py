"""sq_expand: a tight 15-minute box broken in the direction the day has already taken. A SHADOW book, added on
16 Nov 2026 (docs/65).

A new entry style (agent a15_new_trend, 16 Nov 2026): it is NOT the c20 pullback. It needs no impulse and no retrace.
It buys when a quiet market starts to move again in the direction the day has already taken. This file is the research
class data/research/16nov/agents/a15_new_trend/sq_expand.py (its twin there: class SQ2 in ideas2.py) moved into the
engine with no decision changed; what differs is listed under PORT below.

THE RULE (every number was fixed before the first result was seen, except the first-cross wording: version 1 compared
the price with the high up to the previous second and fired only on a one-point jump; see ideas2.py)
  fs    = the parity forward smoothed with a 5-second EMA (the champion's own smoothing)
  box   = the high and low of fs over the 900 seconds that ended 60 seconds ago
  tight = (box high - box low) <= 0.6 x the median range of the day's completed 15-minute blocks (09:15-09:30,
          09:30-09:45, ...; at least three blocks, so nothing before 10:00)
  day   = fs is at least 0.15 % of the day's first fs above the open (up day) or below it (down day)
  BUY a CALL on an up day the first second fs is 1 point above the box high (it was not in the last 60 seconds);
  BUY a PUT on a down day the first second fs is 1 point below the box low.
  At most one signal per side per 900 seconds, counted whether or not the book could take it.
  Entries 10:00 to 14:30 (to 14:15 on expiry day); no buy within 60 s of the last exit, nor on a forward that has not
  changed for 5 seconds.
STRIKE  |delta| >= 0.52, nearest 0.55 (0.65 on expiry day), among the at-the-money strike +-3, live ask (age <= 5 s).
EXITS (a plain ladder, the same on every trade)
  SL         bid <= entry x 0.85
  GIVEBACK   peak gain >= 30 %: sell when the bid is at or under entry x (1 + 0.5 x peak gain)
  BE         peak gain >= 15 %: sell when the bid is back at the entry
  FWD_TRAIL  fs has given back 40 points (25 on expiry day) from its best since the entry
  TIME       held 90 minutes (15 on expiry day); the adapter forces flat at 15:20 (15:00 on expiry day)
It trades on both day types (normal and expiry) with the two exit sets above. Every rule reads rows <= i only.

EVIDENCE (fastlab, real per-second quotes, buy at the ask and sell at the bid one second later; 12 discovery
sessions, 19 Oct - 13 Nov 2026; out_s07.txt, out_s09.txt, out_s10_table.md in the research folder): 26 trades on 12
sessions, 12 winners, mean +7.4 % a trade, sum of day results +216.5 %, +51.3 % without the best day (19 Oct, an
expiry day). The live account with this book behind the live pool: +987.3 % against +935.5 % (better on 4 days, worse
on 6); as a tier-2 filler with take-over: +914.2 %.
THIN: three trades carry the sum, all six trades of the last four sessions (9-13 Nov) lost, the second half of the
sessions is -9.0 %, and against a random minute bought with the day on the same sessions the entry is ahead with
p about 0.10 (normal days alone: no better than the random minute). A shadow, not a live book.
A 10-minute box did better on these sessions and was chosen after seeing them: Strategy(W=600). The adapter builds
Strategy() with the 15-minute default.

PORT (16 Nov 2026). Checked with data/research/16nov/lab.py: this module and the research class give the same 26
trades (every field of every trade) and the same 39 signals on each of the 12 discovery sessions. Changed against the
research class, none of it read by a decision:
  * names: the per-second array of the smoothed forward is `fs` here (research: `fsa`) and its current value is `fnow`
    (research: `fs`). council.Adapter._rules reads `strategy.fs[i]` for the dashboard band of an open position and
    takes `fs` for an array, as in the c20 classes; with a float there it raised TypeError on every second of a
    holding (Adapter.step catches it and the position then shows no band).
  * added for that band only: `p` (the exit set in force, where the adapter looks for sl / trail / hold) and
    `_floor` (the break-even and give-back floor as the adapter shows it).
Cost of on_second: about 5 % of c20_9y's, the two timed together on the same session (16 Nov, a loaded machine).
NOT TESTED by the fast simulator, which starts every session at 09:15, never restarts and fills in one second:
  * the engine starting or restarting inside the session. The class keeps its state in memory only. After a restart
    the "open" is the first forward seen after it (not the 09:15 one), the 15-minute blocks are counted from then (the
    first one is a part block and counts as a block), so there is no signal for 30 to 45 minutes; the 900-second
    signal gap and the 60-second gap after an exit are forgotten; a held trade's forward trail starts again from the
    forward at the restart; and until the first forward arrives the class decides nothing for a held trade, not even
    the premium stop (the adapter's forced flat still applies).
  * a fill that takes more than one second. The strategy is not stepped while its own order waits (Adapter.step); the
    smoothed forward is caught up afterwards, but a first cross that falls in those seconds is not seen.
"""
from collections import deque

import numpy as np

P = dict(W=900, G=60, C=0.6, M0=0.0015, BUF=1.0, REARM=900, TAU=5.0, T0=45 * 60, T1=315 * 60, T1X=300 * 60, COOL=60, STALE=5,
         DMIN=0.52)
NORM = dict(sl=0.15, trail=40.0, hold=5400, be=0.15, gb=0.30, keep=0.5, dt=0.55)
EXP = dict(sl=0.15, trail=25.0, hold=900, be=0.15, gb=0.30, keep=0.5, dt=0.65)


class _Roll:
    """rolling max / min over the W rows before a given row (monotonic queues)."""

    def __init__(self, W):
        self.W, self.qx, self.qn = W, deque(), deque()

    def push(self, r, x):
        qx, qn = self.qx, self.qn
        while qx and qx[-1][1] <= x:
            qx.pop()
        qx.append((r, x))
        while qn and qn[-1][1] >= x:
            qn.pop()
        qn.append((r, x))

    def ext(self, i):
        qx, qn, lim = self.qx, self.qn, i - self.W
        while qx and qx[0][0] < lim:
            qx.popleft()
        while qn and qn[0][0] < lim:
            qn.popleft()
        return (qx[0][1], qn[0][1]) if qx else None


class Strategy:
    def __init__(self, **kw):
        self.q = dict(P, **kw)
        self.day = None

    def _reset(self, D):
        q = self.q
        self.day = D.day
        self.x = EXP if D.dte0 else NORM
        self.p = self.x                     # display only: Adapter._rules reads sl / trail / hold from `p`
        self.last_i = -1
        self.fnow = np.nan                  # the smoothed forward now
        self.fprev, self.fage = np.nan, 10 ** 6
        self.open = np.nan
        self.fs = np.full(len(D.T), np.nan)  # the smoothed forward, one value a row (rows <= last_i are written)
        self.box, self.rec = _Roll(q["W"]), _Roll(q["G"])
        self.blocks, self._bk, self._bh, self._bl = [], -1, np.nan, np.nan
        self._nb, self._typ = -1, np.nan
        self.last_sig = {"CE": -10 ** 9, "PE": -10 ** 9}
        self.last_exit = -10 ** 9
        self.best = None
        self.log = []                       # (row, side, taken, why)

    def _floor(self, e, g, dte0):
        """Display only (Adapter._rules, the dashboard band): the premium floor in force at peak gain g, as _exit
        applies it. No decision calls this."""
        x = self.x
        if g >= x["gb"]:
            return e * (1.0 + x["keep"] * g), "GIVEBACK"
        if g >= x["be"]:
            return e, "BE_LOCK"
        return None, None

    def _tick(self, r, D):
        f = D.fwd[r]
        fs0 = self.fnow
        if f == f:
            self.fage = self.fage + 1 if f == self.fprev else 0
            self.fprev = f
            self.fnow = f if fs0 != fs0 else fs0 + (f - fs0) / self.q["TAU"]
        else:
            self.fage += 1
        fs = self.fnow
        if fs != fs:
            return
        self.fs[r] = fs
        if fs0 == fs0:
            self.rec.push(r - 1, fs0)
        else:
            self.open = fs
        k = r - 1 - self.q["G"]
        if k >= 0:
            v = self.fs[k]
            if v == v:
                self.box.push(k, v)
        bk = r // 900
        if bk != self._bk:
            if self._bk >= 0 and self._bh == self._bh:
                self.blocks.append(self._bh - self._bl)
            self._bk, self._bh, self._bl = bk, fs, fs
        else:
            if fs > self._bh:
                self._bh = fs
            if fs < self._bl:
                self._bl = fs

    def _signal(self, i):
        q = self.q
        nb = len(self.blocks)
        if nb < 3:
            return None
        if nb != self._nb:
            self._nb, self._typ = nb, float(np.median(self.blocks))
        b = self.box.ext(i - q["G"])
        rc = self.rec.ext(i)
        if b is None or rc is None:
            return None
        bh, bl = b
        if bh - bl > q["C"] * self._typ:
            return None
        fs = self.fnow
        mv = fs - self.open
        m0 = q["M0"] * self.open
        side = None
        if mv >= m0 and fs > bh + q["BUF"] and rc[0] <= bh + q["BUF"]:
            side = "CE"
        elif mv <= -m0 and fs < bl - q["BUF"] and rc[1] >= bl - q["BUF"]:
            side = "PE"
        if side is None or i - self.last_sig[side] < q["REARM"]:
            return None
        self.last_sig[side] = i
        return side, f"SQ box {bh - bl:.0f} pts (typical {self._typ:.0f}) broken, day {mv:+.0f}"

    def _pick(self, i, D, side):
        k0 = D.atm(i)
        if k0 != k0:
            return None
        best, bk = 9.0, None
        dt = self.x["dt"]
        for n in (-3, -2, -1, 0, 1, 2, 3):
            k = k0 + 50 * n
            j = D.col.get((int(k), side))
            if j is None:
                continue
            a = D.ask[i, j]
            if not (a == a and a > 0) or D.age[i, j] > 5:
                continue
            dl = abs(float(D.delta[i, j]))
            if not (dl == dl) or dl < self.q["DMIN"]:
                continue
            if abs(dl - dt) < best:
                best, bk = abs(dl - dt), int(k)
        return bk

    def _exit(self, i, D, pos):
        x, fs = self.x, self.fnow
        ce = pos["rr"] == "CE"
        if self.best is None:
            self.best = fs
        self.best = max(self.best, fs) if ce else min(self.best, fs)
        give = (self.best - fs) if ce else (fs - self.best)
        bid = D.bid[i, pos["j"]]
        e = pos["entry"]
        why = None
        if bid == bid:
            g = pos["peak_bid"] / e - 1.0
            if bid <= e * (1.0 - x["sl"]):
                why = "SL"
            elif g >= x["gb"] and bid <= e * (1.0 + x["keep"] * g):
                why = "GIVEBACK"
            elif g >= x["be"] and bid <= e:
                why = "BE"
        if why is None and give >= x["trail"]:
            why = "FWD_TRAIL"
        if why is None and i - pos["i_in"] >= x["hold"]:
            why = "TIME"
        if why:
            self.last_exit = i
            self.best = None
            return ("SELL", why)
        return None

    def on_second(self, i, D, pos):
        if self.day != D.day:
            self._reset(D)
        for r in range(self.last_i + 1, i + 1):          # also the seconds the adapter skipped while an order filled
            self._tick(r, D)
        self.last_i = i
        if self.fnow != self.fnow:
            return None
        sig = self._signal(i)                              # counted while holding too
        if pos is not None:
            if sig:
                self.log.append((int(i), sig[0], False, sig[1]))
            return self._exit(i, D, pos)
        if sig is None:
            return None
        q = self.q
        side, why = sig
        k = None
        if q["T0"] <= i <= (q["T1X"] if D.dte0 else q["T1"]) and i - self.last_exit >= q["COOL"] and self.fage < q["STALE"]:
            k = self._pick(i, D, side)
        self.log.append((int(i), side, k is not None, why))
        if k is None:
            return None
        self.best = None
        return ("BUY", k, side, why)
