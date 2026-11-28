"""tbase: the common part of the a15 trend / momentum entry ideas (16 Nov 2026 investigation, agent a15_new_trend).

A council-style strategy: on_second(i, D, pos) -> None | ("BUY", strike, "CE"|"PE", why) | ("SELL", why).
Everything is built second by second from rows <= i (no look-ahead), so the same class can run in the engine.

What the base keeps (all from the parity forward D.fwd, smoothed with the champion's 5-second EMA = "fs"):
  open            the first smoothed forward of the day
  hi / lo         the day's extremes of fs BEFORE the current second, and the second each was set (hi_i / lo_i)
  twap            the running mean of fs since the open (a volume-free stand-in for the VWAP)
  roll[W]         exact rolling high / low of fs over the W seconds before the current second
  blocks          the range of each completed 15-minute block (the day's typical range)
  path5           sum of |5-minute moves| since the open -> er_day = |fs - open| / path5 (the day's trend efficiency)
  sisters         BANKNIFTY futures and the FINNIFTY index: their day open and first-hour high / low

The plain exit (one ladder for every idea; normal day / expiry day):
  SL         bid <= entry x (1 - 0.15)
  GIVEBACK   peak gain >= 30 %  -> sell when the bid is at or under entry x (1 + 0.5 x peak gain)
  BE         peak gain >= 15 %  -> sell when the bid is back at the entry
  FWD_TRAIL  the smoothed forward gives back 40 points (25 on expiry day) from its best since the entry
  TIME       held 90 minutes (15 on expiry day);  fastlab / the adapter force flat at 15:20 (15:00 on expiry day)
Strike: |delta| >= 0.52, nearest 0.55 on a normal day, 0.65 on expiry day, a live ask no older than 5 s.
"""
from collections import deque

import numpy as np

PN = dict(sl=0.15, trail=40.0, hold=5400, be=0.15, gb=0.30, keep=0.5, dt=0.55, cool=60)
PX = dict(sl=0.15, trail=25.0, hold=900, be=0.15, gb=0.30, keep=0.5, dt=0.65, cool=60)
TAU = 5.0
DMIN = 0.52


class Roll:
    """exact rolling max / min over the W rows before the current one (monotonic queues, O(1) amortised)."""
    __slots__ = ("W", "qx", "qn")

    def __init__(self, W):
        self.W, self.qx, self.qn = W, deque(), deque()

    def push(self, r, x):                     # row r's value joins the window of the rows after it
        qx, qn = self.qx, self.qn
        while qx and qx[-1][1] <= x:
            qx.pop()
        qx.append((r, x))
        while qn and qn[-1][1] >= x:
            qn.pop()
        qn.append((r, x))

    def ext(self, i):                         # (high, low, rows covered) of rows i-W .. i-1
        qx, qn, lim = self.qx, self.qn, i - self.W
        while qx and qx[0][0] < lim:
            qx.popleft()
        while qn and qn[0][0] < lim:
            qn.popleft()
        if not qx:
            return None
        return qx[0][1], qn[0][1]


class Base:
    NAME = "base"
    WINS = ()                 # rolling windows (seconds) the idea reads
    T0 = 45 * 60              # first new entry 10:00
    T1 = 315 * 60             # last new entry 14:30 (expiry day: T1X)
    T1X = 300 * 60            # 14:15
    DAYS = "all"              # "all" | "normal" | "expiry": the day types the idea trades
    PN, PX = PN, PX
    AUX = None                # research only: {day: {"vwap": array}} (the session VWAP of the future, causal)

    def __init__(self):
        self.day = None

    # ------------------------------------------------------------------ the day's state
    def _reset(self, D):
        self.day = D.day
        self.p = self.PX if D.dte0 else self.PN
        self.last_i = -1
        self.fs = np.nan
        self.fprev, self.fage = np.nan, 10 ** 6
        self.open = np.nan
        self.hi = self.lo = np.nan
        self.hi_i = self.lo_i = -1
        self.n, self.sm = 0, 0.0
        self.twap = np.nan
        self.roll = {W: Roll(W) for W in self.WINS}
        self.blocks = []                     # ranges of completed 15-minute blocks
        self._bk, self._bh, self._bl = -1, np.nan, np.nan
        self.path5, self._c5, self._m5 = 0.0, np.nan, -1
        self.b_open = self.f_open = np.nan   # sisters
        self.b_h1 = self.b_l1 = self.f_h1 = self.f_l1 = np.nan
        self.n_h1 = self.n_l1 = np.nan       # the index's own first-hour range (of fs)
        self.last_exit = -10 ** 9
        self.best = None
        self.n_buys = 0
        self.log = []
        N = len(D.T)                         # the day so far, by row (rows <= the current one are filled)
        self.fsa = np.full(N, np.nan)        # fs
        self.rhi = np.full(N, np.nan)        # the day's high of fs up to and including the row
        self.rlo = np.full(N, np.nan)
        self.rhi_i = np.zeros(N, dtype=np.int64)   # the row that high was set
        self.rlo_i = np.zeros(N, dtype=np.int64)
        self._idea_reset(D)

    def _idea_reset(self, D):
        pass

    def _tick(self, r, D):
        """advance the day's state by row r (called once for every row, also the rows the adapter skipped)."""
        f = D.fwd[r]
        fs0 = self.fs
        if f == f:
            self.fage = self.fage + 1 if f == self.fprev else 0
            self.fprev = f
            self.fs = f if fs0 != fs0 else fs0 + (f - fs0) / TAU
        else:
            self.fage += 1
        fs = self.fs
        if fs != fs:
            return
        self.fsa[r] = fs
        if r > 0 and self.rhi[r - 1] >= fs:
            self.rhi[r], self.rhi_i[r] = self.rhi[r - 1], self.rhi_i[r - 1]
        else:
            self.rhi[r], self.rhi_i[r] = fs, r
        if r > 0 and self.rlo[r - 1] <= fs:
            self.rlo[r], self.rlo_i[r] = self.rlo[r - 1], self.rlo_i[r - 1]
        else:
            self.rlo[r], self.rlo_i[r] = fs, r
        if fs0 == fs0:                        # row r-1 joins the windows and the day's extremes "before now"
            for q in self.roll.values():
                q.push(r - 1, fs0)
            if not self.hi >= fs0:
                self.hi, self.hi_i = fs0, r - 1
            if not self.lo <= fs0:
                self.lo, self.lo_i = fs0, r - 1
        else:
            self.open = fs
        self.n += 1
        self.sm += fs
        self.twap = self.sm / self.n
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
        m5 = r // 300
        if m5 != self._m5:
            if self._c5 == self._c5 and fs0 == fs0:
                self.path5 += abs(fs0 - self._c5)
            if fs0 == fs0:
                self._c5 = fs0
            elif self._c5 != self._c5:
                self._c5 = fs
            self._m5 = m5
        b, g = D.bnf[r], D.fin[r]
        if b == b and b > 0:
            if self.b_open != self.b_open:
                self.b_open = b
            if r < 3600:
                self.b_h1 = b if not self.b_h1 >= b else self.b_h1
                self.b_l1 = b if not self.b_l1 <= b else self.b_l1
        if g == g and g > 0:
            if self.f_open != self.f_open:
                self.f_open = g
            if r < 3600:
                self.f_h1 = g if not self.f_h1 >= g else self.f_h1
                self.f_l1 = g if not self.f_l1 <= g else self.f_l1
        if r < 3600:
            self.n_h1 = fs if not self.n_h1 >= fs else self.n_h1
            self.n_l1 = fs if not self.n_l1 <= fs else self.n_l1
        self._idea_tick(r, D, fs)

    def _idea_tick(self, r, D, fs):
        pass

    def er_day(self):
        """|move since the open| / sum of |5-minute moves| since the open (1 = a straight line)."""
        return abs(self.fs - self.open) / self.path5 if self.path5 > 0 else np.nan

    # ------------------------------------------------------------------ strike
    def _pick(self, i, D, side):
        k0 = D.atm(i)
        if k0 != k0:
            return None
        best, bk = 9.0, None
        dt = self.p["dt"]
        for q in (-3, -2, -1, 0, 1, 2, 3):
            k = k0 + 50 * q
            j = D.col.get((int(k), side))
            if j is None:
                continue
            a = D.ask[i, j]
            if not (a == a and a > 0) or D.age[i, j] > 5:
                continue
            dl = abs(float(D.delta[i, j]))
            if not (dl == dl) or dl < DMIN:
                continue
            if abs(dl - dt) < best:
                best, bk = abs(dl - dt), int(k)
        return bk

    # ------------------------------------------------------------------ exits
    def _exit(self, i, D, pos):
        p = self.p
        fs = self.fs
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
            if bid <= e * (1.0 - p["sl"]):
                why = "SL"
            elif g >= p["gb"] and bid <= e * (1.0 + p["keep"] * g):
                why = "GIVEBACK"
            elif g >= p["be"] and bid <= e:
                why = "BE"
        if why is None and give >= p["trail"]:
            why = "FWD_TRAIL"
        if why is None and i - pos["i_in"] >= p["hold"]:
            why = "TIME"
        if why is None:
            why = self._idea_exit(i, D, pos)
        if why:
            self.last_exit = i
            self.best = None
            self._on_exit(i, D, pos, why)
            return ("SELL", why)
        return None

    def _idea_exit(self, i, D, pos):
        return None

    def _on_exit(self, i, D, pos, why):
        pass

    # ------------------------------------------------------------------ per second
    def on_second(self, i, D, pos):
        if self.day != D.day:
            self._reset(D)
        for r in range(self.last_i + 1, i + 1):
            self._tick(r, D)
        self.last_i = i
        if self.fs != self.fs:
            return None
        if pos is not None:
            self._signal(i, D, True)                      # the idea keeps its state while a trade is on
            return self._exit(i, D, pos)
        sig = self._signal(i, D, False)
        if sig is None:
            return None
        side, why = sig
        self.log.append((D.day, int(i), side, why))
        if self.DAYS != "all" and (self.DAYS == "expiry") != bool(D.dte0):
            return None
        if i < self.T0 or i > (self.T1X if D.dte0 else self.T1) or i - self.last_exit < self.p["cool"]:
            return None
        if self.fage >= 5:                                # no new buy on a forward that has not moved for 5 s
            return None
        k = self._pick(i, D, side)
        if k is None:
            return None
        self.best = None
        self.n_buys += 1
        return ("BUY", k, side, f"{self.NAME} {why}")

    def _signal(self, i, D, holding):
        """-> (side, why) at the second the idea fires, else None. Called every second, holding or not."""
        return None
