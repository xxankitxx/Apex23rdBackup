"""ideas: the five trend / momentum entries of the charter, each a yes/no rule on the day's state (a15_new_trend).

Version 1 of every idea was written BEFORE any result was seen, with round numbers chosen by reasoning:
  VR  reclaim of the session average after a failed break of it, on a day that had lived on one side of it
  SQ  a tight 15-minute box (range contraction) broken in the direction of the day's move
  L2  the second leg: a new day extreme after a pause of 20+ minutes that gave back under 38 % of the first leg
  H1  break of the first hour's range after 10:15 with BANKNIFTY and FINNIFTY beyond their own first-hour ranges
  NH  a new day high / low after noon on a day that has trended since the open
All read rows <= i only. Exits: the plain ladder in tbase.py. See s02_v1.py for the results.
"""
import numpy as np

from tbase import Base


class VR(Base):
    """VWAP reclaim after a failed break.
    The day has a side: before the break at least SHARE of the seconds since 09:20 were on one side of the anchor
    (and 30 minutes of history exist). A break = the price goes B points through the anchor against that side. It
    FAILS when the price is back B points on the day's side within DMIN_S .. DMAX_S seconds: buy with the day's side.
    Anchor: "twap" = running mean of the smoothed forward (what a council class can build itself);
            "vwap" = the future's session VWAP against the future's 5-s smoothed mid (research side-channel AUX)."""
    NAME = "vr"
    ANCHOR = "twap"
    B = 3.0
    SHARE = 0.70
    DMIN_S, DMAX_S = 60, 1800

    def _idea_reset(self, D):
        self.ab = self.tot = 0
        self.brk = None                     # [side, start row, share at the start, dead]
        self.d = np.nan
        self.us = np.nan
        self._vw = ((self.AUX or {}).get(D.day) or {}).get("vwap") if self.ANCHOR == "vwap" else None

    def _idea_tick(self, r, D, fs):
        if self.ANCHOR == "vwap":
            u = D.fut[r]
            if u == u:
                self.us = u if self.us != self.us else self.us + (u - self.us) / 5.0
            a = self._vw[r] if self._vw is not None else np.nan
            d = self.us - a
        else:
            d = fs - self.twap
        self.d = d
        if r >= 300 and d == d:
            self.tot += 1
            if d > 0:
                self.ab += 1

    def _signal(self, i, D, holding):
        d = self.d
        if d != d or self.tot < 1800:
            return None
        sh = self.ab / self.tot
        b = self.brk
        if b is None:
            if d < -self.B and sh >= self.SHARE:
                self.brk = ["CE", i, sh, False]
            elif d > self.B and 1.0 - sh >= self.SHARE:
                self.brk = ["PE", i, 1.0 - sh, False]
            return None
        side, i0, s0, dead = b
        dd = d if side == "CE" else -d
        if dd > self.B:                                   # back on the day's side
            self.brk = None
            dur = i - i0
            if not dead and self.DMIN_S <= dur <= self.DMAX_S:
                return side, f"reclaim after {dur}s through the {self.ANCHOR}, day share {s0:.2f}"
            return None
        if i - i0 > self.DMAX_S:
            b[3] = True                                   # the break held: no longer a failed break
        return None


class SQ(Base):
    """Contraction then expansion with the day.
    The W seconds before now are a tight box: its range is at most C x the median range of the day's completed
    15-minute blocks (at least 3 blocks). The day has a direction: the smoothed forward is M0 (fraction of the open)
    away from the open. Buy when the price leaves the box by BUF points in the day's direction. One signal per side
    per REARM seconds."""
    NAME = "sq"
    W = 900
    WINS = (900,)
    C = 0.6
    M0 = 0.0015
    BUF = 1.0
    REARM = 900

    def _idea_reset(self, D):
        self.last_sig = {"CE": -10 ** 9, "PE": -10 ** 9}
        self._nb, self._typ = -1, np.nan

    def _signal(self, i, D, holding):
        nb = len(self.blocks)
        if nb < 3:
            return None
        if nb != self._nb:
            self._nb, self._typ = nb, float(np.median(self.blocks))
        ext = self.roll[self.W].ext(i)
        if ext is None:
            return None
        bh, bl = ext
        if bh - bl > self.C * self._typ:
            return None
        fs = self.fs
        mv = fs - self.open
        m0 = self.M0 * self.open
        side = "CE" if (mv >= m0 and fs > bh + self.BUF) else ("PE" if (mv <= -m0 and fs < bl - self.BUF) else None)
        if side is None or i - self.last_sig[side] < self.REARM:
            return None
        self.last_sig[side] = i
        return side, f"box {bh - bl:.0f} pts (typical {self._typ:.0f}) broken, day {mv:+.0f}"


class L2(Base):
    """The second leg after a shallow sideways pause.
    Up: the day's low came before the day's high, the leg high - low is at least LEG (fraction of the open), the high
    is at least PAUSE seconds old, and since the high the price never gave back more than RET of the leg. Buy the
    second the price makes a new day high by BUF points. Mirror for a down day."""
    NAME = "l2"
    LEG = 0.0025
    PAUSE = 1200
    RET = 0.382
    BUF = 1.0

    def _idea_reset(self, D):
        self._hk = self._lk = None
        self.plo = self.phi = np.nan

    def _idea_tick(self, r, D, fs):
        if self.hi_i != self._hk:
            self._hk, self.plo = self.hi_i, fs
        elif fs < self.plo:
            self.plo = fs
        if self.lo_i != self._lk:
            self._lk, self.phi = self.lo_i, fs
        elif fs > self.phi:
            self.phi = fs

    def _signal(self, i, D, holding):
        fs, hi, lo = self.fs, self.hi, self.lo
        if not (hi == hi and lo == lo):
            return None
        leg = hi - lo
        if leg < self.LEG * self.open:
            return None
        if fs > hi + self.BUF and i - self.hi_i >= self.PAUSE and self.lo_i < self.hi_i \
                and hi - self.plo <= self.RET * leg:
            return "CE", f"new high after {(i - self.hi_i) // 60} min pause, leg {leg:.0f}, gave back {hi - self.plo:.0f}"
        if fs < lo - self.BUF and i - self.lo_i >= self.PAUSE and self.hi_i < self.lo_i \
                and self.phi - lo <= self.RET * leg:
            return "PE", f"new low after {(i - self.lo_i) // 60} min pause, leg {leg:.0f}, gave back {self.phi - lo:.0f}"
        return None


class H1(Base):
    """First-hour range break after 10:15, the three indices agreeing.
    The first hour's high and low (09:15-10:15) of the smoothed forward, of the BANKNIFTY future and of the FINNIFTY
    index. From 10:15: the first second the forward is BUF points beyond its range while (AGREE) both sisters are
    beyond the same side of their own ranges. One signal per side per day."""
    NAME = "h1"
    T0 = 3600
    BUF = 2.0
    AGREE = True

    def _idea_reset(self, D):
        self.done = {"CE": False, "PE": False}

    def _signal(self, i, D, holding):
        if i < 3600:
            return None
        fs = self.fs
        if fs > self.n_h1 + self.BUF and not self.done["CE"]:
            if not self.AGREE or (D.bnf[i] > self.b_h1 and D.fin[i] > self.f_h1):
                self.done["CE"] = True
                return "CE", f"first-hour high {self.n_h1:.0f} broken" + (", sisters agree" if self.AGREE else "")
        if fs < self.n_l1 - self.BUF and not self.done["PE"]:
            if not self.AGREE or (D.bnf[i] < self.b_l1 and D.fin[i] < self.f_l1):
                self.done["PE"] = True
                return "PE", f"first-hour low {self.n_l1:.0f} broken" + (", sisters agree" if self.AGREE else "")
        return None


class NH(Base):
    """A new day extreme after noon on a day that has trended since the open.
    Up: after 12:00 the price makes a new day high by BUF points, the previous high is at least AGE seconds old, the
    price is at least MV (fraction of the open) above the open, and the day's low was set in the first EARLY seconds.
    Mirror for a down day."""
    NAME = "nh"
    T0 = 165 * 60
    T1 = 330 * 60
    MV = 0.0017
    AGE = 600
    EARLY = 3600
    BUF = 1.0

    def _signal(self, i, D, holding):
        if i < self.T0:
            return None
        fs, hi, lo = self.fs, self.hi, self.lo
        if not (hi == hi and lo == lo):
            return None
        mv = fs - self.open
        m0 = self.MV * self.open
        if fs > hi + self.BUF and i - self.hi_i >= self.AGE and mv >= m0 and self.lo_i < self.EARLY:
            return "CE", f"new day high after noon, day {mv:+.0f}, low at {self.lo_i // 60} min"
        if fs < lo - self.BUF and i - self.lo_i >= self.AGE and -mv >= m0 and self.hi_i < self.EARLY:
            return "PE", f"new day low after noon, day {mv:+.0f}, high at {self.hi_i // 60} min"
        return None


class VRv(VR):
    NAME = "vr_vwap"
    ANCHOR = "vwap"


class H1n(H1):
    """control: the first-hour break of the index alone, no sister agreement."""
    NAME = "h1_alone"
    AGREE = False


V1 = [VR, VRv, SQ, L2, H1, H1n, NH]
