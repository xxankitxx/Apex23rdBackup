"""rev_ideas: reversal / mean-reversion entries for RANGE days (agent a16_new_revert, 16 Nov 2026).

Four entry ideas, each a council-style strategy class (on_second(i, D, pos) -> ("BUY", strike, "CE"|"PE", why) /
("SELL", why) / None), all on ONE plain base class. None of them is a c20 class: own state, own strike pick, own exits.

  FailedBreak   the day's high (low) had stood for MATURE s, price breaks it by MINX..MAXX points, cannot hold and is
                back inside by BACK points within NMAX s  ->  buy a PUT (CALL): trade back into the range.
  VwapStall     price is stretched Z day-sigmas from the session average price, the stretch has made no new extreme
                for STALL s and has turned PB day-sigmas, and the day's efficiency so far is low  ->  trade back
                toward the average.
  PrevDayReject spot comes from FAR points away to within NEAR points of the previous day's high / low / close, does
                not get through by more than BRK, and backs off REJ points  ->  trade away from the level.
  Exhaustion    a fast one-way move (V day-sigmas in 10 min), then two lower highs (higher lows) on 1-minute bars
                ->  trade against the move.

Common rules (the owner's): buy only, |delta| >= 0.52, one position, normal days only, entries 10:00 to 14:30.
Exits (plain): premium stop SL, premium target TP (or a give-back trail), a structure stop where the idea names one,
a time limit HOLD; forced flat 15:20 by the engine. Every rule reads rows <= i only; running state is updated one row
at a time (rows the engine skips while an order is pending are caught up from D, as c20_9x "catch" does).
"""
import math

import numpy as np

SIG_FALLBACK_IV = 13.0     # vol pts, only when no ATM IV can be read at 09:45 (never happened on the 12 fast days)


def _f(x):
    x = float(x)
    return x if x == x else None


class RevBase:
    NAME = "rev"
    NORMAL_ONLY = True
    T0, T1 = 45 * 60, 315 * 60            # entries from 10:00 to 14:30 (rows since 09:15)
    SL, TP, HOLD = 0.13, 0.20, 40 * 60    # premium stop, premium target (None: no target), time limit
    TR_ARM, TR_KEEP = None, 0.5           # give-back trail: once the peak gain >= TR_ARM, sell at entry*(1+TR_KEEP*peak)
    COOL, MAX_TRADES = 300, 6             # s after an exit; entries a day
    DT, DMIN, SPREAD_MAX = 0.52, 0.52, 0.02
    ER_MAX = None                         # range-day gate: day efficiency so far must be below this (None: no gate)
    ER_MIN_MIN = 30                       # minutes of day needed before the efficiency is read
    SIG_ROW = 30 * 60                     # the day's sigma is fixed from the ATM IV at 09:45
    TH_MAX = None                         # greeks gate: |theta| per minute * HOLD minutes / ask must be below this
    IVR_MAX = None                        # greeks gate: ATM IV now minus its median since 09:20 must be below this (vol pts)
    USE_VWAP = False                      # session average price: time-weighted forward (False) or futures VWAP (True)
    TAU = 5.0                             # smoothing of the forward, seconds (the champion's)

    def __init__(self):
        self.day = None

    # ------------------------------------------------------------------ state
    def _reset(self, D):
        self.day = D.day
        n = len(D.fwd)
        self.fs = np.full(n, np.nan)
        self.last = -1
        self.f = None                     # smoothed forward now
        self.f0 = None                    # the day's first smoothed forward
        self.hi = self.lo = None
        self.hi_i = self.lo_i = 0
        self.sum_f, self.n_f = 0.0, 0
        self.pv, self.vv, self.v_prev = 0.0, 0.0, None
        self.fu = None                    # smoothed future
        self.cl = []                      # 1-minute closes of the smoothed forward
        self.bh, self.bl = [], []         # 1-minute highs and lows
        self._bh = self._bl = None
        self.path = 0.0
        self.sig = None                   # the day's sigma, points
        self.ivs = []                     # ATM IV once a minute (vol pts) since 09:20
        self.last_exit = -10 ** 9
        self.n_tr = 0
        self.pctx = None
        self.log = []
        self._init(D)

    def _init(self, D):
        pass

    def _atm_iv(self, i, D):
        k = D.atm(i)
        if k != k:
            return None
        v = [float(D.iv[i, j]) for j in (D.col.get((int(k), "CE")), D.col.get((int(k), "PE")))
             if j is not None and np.isfinite(D.iv[i, j]) and D.iv[i, j] > 0]
        return sum(v) / len(v) if v else None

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
            self._bh = self._bl = f
        self._tick(r, D, f)               # the idea's own state machine sees the OLD day high / low first
        if f > self.hi:
            self.hi, self.hi_i = f, r
        if f < self.lo:
            self.lo, self.lo_i = f, r
        self.sum_f += f
        self.n_f += 1
        fv = getattr(D, "fvol", None)
        if fv is not None:
            u = float(D.fut[r])
            if u == u:
                self.fu = u if self.fu is None else self.fu + (u - self.fu) / 5.0
            v = float(fv[r])
            if v == v:
                if self.v_prev is not None and v > self.v_prev and u == u:
                    self.pv += u * (v - self.v_prev)
                    self.vv += v - self.v_prev
                self.v_prev = v
        if f > self._bh:
            self._bh = f
        if f < self._bl:
            self._bl = f
        if r % 60 == 59:
            if self.cl:
                self.path += abs(f - self.cl[-1])
            self.cl.append(f)
            self.bh.append(self._bh)
            self.bl.append(self._bl)
            self._bh = self._bl = f
            if r >= 300:
                a = self._atm_iv(r, D)
                if a is not None:
                    self.ivs.append(a)
            self._minute(r, D, f)
        if self.sig is None and r >= self.SIG_ROW:
            a = self._atm_iv(r, D)
            if a is None and r >= self.SIG_ROW + 600:
                a = SIG_FALLBACK_IV
            if a is not None:
                self.sig = f * a / 100.0 / math.sqrt(252.0)

    def _tick(self, r, D, f):
        pass

    def _minute(self, r, D, f):
        pass

    # ------------------------------------------------------------------ readings
    def er_day(self):
        if len(self.cl) < self.ER_MIN_MIN or self.path <= 0:
            return None
        return abs(self.cl[-1] - self.f0) / self.path

    def avg(self):
        """the session average price and the price to compare with it"""
        if self.USE_VWAP:
            if self.vv <= 0 or self.fu is None:
                return None, None
            return self.pv / self.vv, self.fu
        if not self.n_f:
            return None, None
        return self.sum_f / self.n_f, self.f

    # ------------------------------------------------------------------ strike and gates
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
            if self.TH_MAX is not None:
                th = abs(float(D.theta[i, j]))
                if not (th == th) or th * (self.HOLD / 60.0) / a > self.TH_MAX:
                    continue
            d = abs(dl - self.DT)
            if best is None or d < best[0]:
                best = (d, k)
        return None if best is None else best[1]

    def _gates(self, i, D):
        if self.ER_MAX is not None:
            e = self.er_day()
            if e is None or e >= self.ER_MAX:
                return "er"
        if self.IVR_MAX is not None and len(self.ivs) >= 10:
            a = self._atm_iv(i, D)
            if a is not None and a - float(np.median(self.ivs)) > self.IVR_MAX:
                return "iv"
        return None

    # ------------------------------------------------------------------ per second
    def on_second(self, i, D, pos):
        if self.day != D.day:
            self._reset(D)
        for r in range(self.last + 1, i + 1):
            self._row(r, D)
        self.last = i
        if self.NORMAL_ONLY and D.dte0:
            return None
        if pos is not None:
            return self._exit(i, D, pos)
        ev = self._event(i, D)
        if ev is None:
            return None
        side, why, ctx = ev
        ok = self.T0 <= i <= self.T1 and i - self.last_exit >= self.COOL and self.n_tr < self.MAX_TRADES
        g = self._gates(i, D) if ok else "clock"
        k = self._pick(i, D, side) if g is None else None
        self.log.append((D.day, int(i), side, why, g or ("no strike" if k is None else "BUY")))
        if k is None:
            return None
        self.n_tr += 1
        self.pctx = dict(ctx or {}, side=side, i=i)
        return ("BUY", k, side, f"{self.NAME} {why}")

    def _event(self, i, D):
        """(side, why, ctx) on the second an entry signal completes, else None. Consumed when read."""
        return None

    def _stop_hit(self, i, D, pos, f):
        """the idea's own structure stop / price target: a reason text or None"""
        return None

    def _exit(self, i, D, pos):
        b = float(D.bid[i, pos["j"]])
        if not (b == b):
            return None
        e = float(pos["entry"])
        why = None
        if b <= e * (1.0 - self.SL):
            why = "SL"
        elif self.TP is not None and b >= e * (1.0 + self.TP):
            why = "TP"
        else:
            g = max(float(pos["peak_bid"]), b) / e - 1.0
            if self.TR_ARM is not None and g >= self.TR_ARM and b <= e * (1.0 + self.TR_KEEP * g):
                why = "TRAIL"
            elif i - pos["i_in"] >= self.HOLD:
                why = "TIME"
            elif self.f is not None:
                why = self._stop_hit(i, D, pos, self.f)
        if why:
            self.last_exit = i
            return ("SELL", why)
        return None


# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
class FailedBreak(RevBase):
    """A: the day's high / low breaks and cannot hold."""
    NAME = "FBRK"
    MATURE = 20 * 60      # the level had stood this long before the break
    MINX, MAXX = 3.0, 30.0  # the break went at least / at most this far beyond the level (points)
    BACK = 3.0            # back inside the level by this much
    NMAX = 15 * 60        # ... within this long after the break
    XSTOP = 3.0           # structure stop: the forward passes the failed break's extreme by this much
    OR_ONLY = False       # only a level made in the first 30 minutes (the opening range)
    WIN = None            # None: the DAY's high / low. Seconds: the high / low of the last WIN seconds (1-minute bars)

    def _init(self, D):
        self.ep = {+1: None, -1: None}     # up-break / down-break episode: [level, break row, extreme]
        self.ev = None
        self.rl = {+1: None, -1: None}     # rolling level (WIN): (price, row it was made), None while it is not mature

    def _minute(self, r, D, f):
        if self.WIN is None:
            return
        W, M = self.WIN // 60, self.MATURE // 60
        n = len(self.bh)
        if n < M + 5:
            return
        for sg, src in ((+1, self.bh), (-1, self.bl)):
            seg = src[-W:]
            top = max(seg) if sg > 0 else min(seg)
            age = len(seg) - 1 - max(q for q, v in enumerate(seg) if v == top)      # minutes since the extreme bar
            self.rl[sg] = (top, r - 60 * age) if age >= M else None

    def _tick(self, r, D, f):
        for sg in (+1, -1):
            ep = self.ep[sg]
            if self.WIN is None:
                lvl, lvl_i = (self.hi, self.hi_i) if sg > 0 else (self.lo, self.lo_i)
            elif self.rl[sg] is None and ep is None:
                continue
            else:
                lvl, lvl_i = self.rl[sg] if self.rl[sg] is not None else (ep[0], r)
            if ep is None:
                if sg * (f - lvl) > 0 and r - lvl_i >= self.MATURE and (not self.OR_ONLY or lvl_i < 1800):
                    self.ep[sg] = [lvl, r, f]
                continue
            if sg * (f - ep[2]) > 0:
                ep[2] = f
            if r - ep[1] > self.NMAX or sg * (ep[2] - ep[0]) > self.MAXX:
                self.ep[sg] = None         # it held, or it ran: not a failed break
            elif sg * (f - ep[0]) <= -self.BACK:
                if sg * (ep[2] - ep[0]) >= self.MINX:
                    self.ev = (r, "PE" if sg > 0 else "CE",
                               f"{'high' if sg > 0 else 'low'} {ep[0]:.0f} broken by {abs(ep[2] - ep[0]):.0f}, back inside in {r - ep[1]} s",
                               {"ext": ep[2]})
                self.ep[sg] = None

    def _event(self, i, D):
        ev, self.ev = self.ev, None
        if ev is None or ev[0] != i:
            return None
        return ev[1], ev[2], ev[3]

    def _stop_hit(self, i, D, pos, f):
        c = self.pctx
        if c and self.XSTOP is not None:
            sg = 1.0 if pos["rr"] == "PE" else -1.0          # a put was bought under a failed HIGH
            if sg * (f - c["ext"]) >= self.XSTOP:
                return "XSTOP"
        return None


class VwapStall(RevBase):
    """B: stretched from the session average price, stalled and turned, on a low-efficiency day."""
    NAME = "VSTL"
    Z = 0.30              # stretch, day sigmas
    STALL = 5 * 60        # no new extreme for this long
    PB = 0.04             # turned back at least this much from the extreme, day sigmas
    KEEP = 0.5            # still at least KEEP * Z away from the average (room to run)
    ER_MAX = 0.25
    TGT_AVG = True        # sell when the price reaches the average
    XSTOP = 3.0

    def _init(self, D):
        self.st = None                     # [sign, extreme price, extreme row, fired]
        self.ev = None

    def _tick(self, r, D, f):
        if self.sig is None:
            return
        a, p = self.avg()
        if a is None:
            return
        dev = p - a
        z = self.Z * self.sig
        st = self.st
        if st is None:
            if abs(dev) >= z:
                self.st = [1 if dev > 0 else -1, p, r, False]
            return
        sg = st[0]
        if sg * dev < 0.3 * z:
            self.st = None                 # the stretch is over
            return
        if sg * (p - st[1]) > 0:
            st[1], st[2] = p, r
            return
        if (not st[3] and r - st[2] >= self.STALL and sg * (st[1] - p) >= self.PB * self.sig
                and sg * dev >= self.KEEP * z):
            st[3] = True
            self.ev = (r, "PE" if sg > 0 else "CE",
                       f"{dev:+.0f} from the average (line {z:.0f}), no new extreme for {r - st[2]} s, turned {abs(st[1] - p):.0f}",
                       {"ext": st[1], "sg": sg})

    def _event(self, i, D):
        ev, self.ev = self.ev, None
        if ev is None or ev[0] != i:
            return None
        return ev[1], ev[2], ev[3]

    def _stop_hit(self, i, D, pos, f):
        c = self.pctx
        if not c:
            return None
        a, p = self.avg()
        if a is None:
            return None
        if self.TGT_AVG and c["sg"] * (p - a) <= 0:
            return "AVG"
        if self.XSTOP is not None and c["sg"] * (p - c["ext"]) >= self.XSTOP:
            return "XSTOP"
        return None


class PrevDayReject(RevBase):
    """C: a rejection at the previous day's high, low or close (spot terms)."""
    NAME = "PDRJ"
    LEVELS = None          # (high, low, close) of the previous session: set by the test harness / the engine's file
    FAR, NEAR, BRK, REJ = 25.0, 6.0, 6.0, 12.0
    LOOK = 30 * 60         # it came from FAR away within this long
    NMAX = 15 * 60         # the back-off must come within this long after the first touch
    WHICH = ("PDH", "PDL", "PDC")

    def _init(self, D):
        lv = type(self).LEVELS                 # a function of the day (read through the class: not a bound method)
        lv = lv(D.day) if callable(lv) else lv
        names = ("PDH", "PDL", "PDC")
        self.lv = [(float(v), n) for v, n in zip(lv or (), names) if n in self.WHICH]
        self.s = None                      # smoothed spot
        self.far = {}                      # (level, side) -> last row the spot was FAR away on that side
        self.ep = {}                       # (level, side) -> [first touch row, best]
        self.ev = None

    def _tick(self, r, D, f):
        x = float(D.spot[r])
        if x == x:
            self.s = x if self.s is None else self.s + (x - self.s) / 5.0
        s = self.s
        if s is None:
            return
        for lv, name in self.lv:
            for sg in (+1, -1):            # +1: the spot comes from BELOW (the level is resistance)
                key = (name, sg)
                d = sg * (s - lv)          # > 0: through the level
                if d <= -self.FAR:
                    self.far[key] = r
                ep = self.ep.get(key)
                if ep is None:
                    if -self.NEAR <= d <= self.BRK and r - self.far.get(key, -10 ** 9) <= self.LOOK:
                        self.ep[key] = [r, s]
                    continue
                if d > self.BRK or r - ep[0] > self.NMAX:
                    self.ep[key] = None    # it went through, or it sat there
                    self.far.pop(key, None)
                    continue
                if sg * (s - ep[1]) > 0:
                    ep[1] = s
                if sg * (ep[1] - s) >= self.REJ:
                    self.ev = (r, "PE" if sg > 0 else "CE",
                               f"{name} {lv:.0f} tested from {'below' if sg > 0 else 'above'} (best {ep[1]:.0f}), backed off {abs(ep[1] - s):.0f}",
                               {"lv": lv, "sg": sg})
                    self.ep[key] = None
                    self.far.pop(key, None)

    def _event(self, i, D):
        ev, self.ev = self.ev, None
        if ev is None or ev[0] != i:
            return None
        return ev[1], ev[2], ev[3]

    def _stop_hit(self, i, D, pos, f):
        c = self.pctx
        if c and self.s is not None and c["sg"] * (self.s - c["lv"]) >= self.BRK + 3.0:
            return "XSTOP"
        return None


class Exhaustion(RevBase):
    """D: a fast one-way move, then two lower highs (higher lows) on 1-minute bars."""
    NAME = "EXHS"
    V = 0.20               # the move over VW minutes, day sigmas
    VW = 10
    TOPW = 15              # the top must be the highest high of this many bars
    RET_MAX = 0.5          # not later than this share of the move already given back
    XSTOP = 3.0

    def _init(self, D):
        self.ev = None
        self.done = {+1: -1, -1: -1}       # the top bar already traded

    def _minute(self, r, D, f):
        n = len(self.cl)
        if self.sig is None or n < self.VW + 4:
            return
        for sg in (+1, -1):
            hs = self.bh if sg > 0 else [-x for x in self.bl]
            # two lower highs: bars n-3 (top), n-2, n-1
            t = n - 3
            if not (hs[t] > hs[t + 1] > hs[t + 2]):
                continue
            if hs[t] < max(hs[max(0, t - self.TOPW):t + 1]) or self.done[sg] == t:
                continue
            base = self.cl[t - self.VW] if t - self.VW >= 0 else None
            if base is None:
                continue
            top = hs[t]
            mv = top - sg * base           # the move into the top over VW minutes
            if mv < self.V * self.sig:
                continue
            if (top - sg * f) > self.RET_MAX * mv:
                continue
            self.done[sg] = t
            self.ev = (r, "PE" if sg > 0 else "CE",
                       f"{'up' if sg > 0 else 'down'} {mv:.0f} in {self.VW} min (line {self.V * self.sig:.0f}), two lower highs",
                       {"ext": sg * top, "sg": sg, "z": mv / self.sig})

    def _event(self, i, D):
        ev, self.ev = self.ev, None
        if ev is None or ev[0] != i:
            return None
        return ev[1], ev[2], ev[3]

    def _stop_hit(self, i, D, pos, f):
        c = self.pctx
        if c and self.XSTOP is not None and c["sg"] * (f - c["ext"]) >= self.XSTOP:
            return "XSTOP"
        return None


def variant(base, name=None, **kw):
    """a subclass of `base` with class attributes overridden (one variant = one set of yes/no settings)."""
    return type(name or base.__name__, (base,), dict(kw))
