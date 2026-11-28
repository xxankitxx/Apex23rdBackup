"""ideas2: version 2 of SQ, L2 and NH. Version 1 had a flaw found on its first run: its "new high" test compared the
price with the high up to the PREVIOUS second, so a price that crept up a fraction of a point a second kept resetting
the level and the rule fired only on a one-point jump within a second (L2 and NH fired once in 12 sessions, both on the
same second). Version 2 says what was meant: the level is the one that stood some time AGO, and the rule fires at the
FIRST second the price is BUF points beyond it.

  first-cross of a standing level X (up):   fs > X + BUF   and   max(fs over the look-back before now) <= X + BUF

Nothing else of the three ideas is changed. VR and H1 never had the flaw (they cross a fixed or slow level).
"""
import numpy as np

from tbase import Base, Roll


class NH2(Base):
    """A new day extreme after noon on a day that has trended since the open.
    Up: X = the day's high as it stood AGE seconds ago; the price was never more than BUF above X in those AGE seconds
    and is now. The day trended: the price is MV (fraction of the open) above the open and the day's low was set in the
    first EARLY seconds. Mirror for a down day."""
    NAME = "nh2"
    T0 = 165 * 60
    T1 = 330 * 60
    MV = 0.0017
    AGE = 600
    EARLY = 3600
    BUF = 1.0
    WINS = (600,)

    def _state(self, i):
        mv = self.fs - self.open
        m0 = self.MV * self.open
        if mv >= m0 and self.rlo_i[i] < self.EARLY:
            return "CE"
        if -mv >= m0 and self.rhi_i[i] < self.EARLY:
            return "PE"
        return None

    def _signal(self, i, D, holding):
        A = self.AGE
        if i < self.T0 or i < A + 60:
            return None
        ext = self.roll[A].ext(i)
        if ext is None:
            return None
        mx, mn = ext
        fs = self.fs
        xh, xl = self.rhi[i - A], self.rlo[i - A]
        st = self._state(i)
        if st == "CE" and fs > xh + self.BUF and mx <= xh + self.BUF:
            return "CE", f"new day high (stood {(i - self.rhi_i[i - A]) // 60} min), day {fs - self.open:+.0f}"
        if st == "PE" and fs < xl - self.BUF and mn >= xl - self.BUF:
            return "PE", f"new day low (stood {(i - self.rlo_i[i - A]) // 60} min), day {fs - self.open:+.0f}"
        return None


class L22(Base):
    """The second leg after a shallow sideways pause.
    Up: X = the day's high as it stood PAUSE seconds ago, set after the day's low of that moment; the leg X - low is at
    least LEG (fraction of the open); in the PAUSE seconds since, the price never went more than BUF above X (sideways)
    nor more than RET x leg below it (shallow); buy the first second it is BUF above X. Mirror for a down day."""
    NAME = "l22"
    LEG = 0.0025
    PAUSE = 1200
    RET = 0.382
    BUF = 1.0
    WINS = (1200,)

    def _signal(self, i, D, holding):
        P = self.PAUSE
        if i < P + 60:
            return None
        ext = self.roll[P].ext(i)
        if ext is None:
            return None
        mx, mn = ext
        fs = self.fs
        xh, xl = self.rhi[i - P], self.rlo[i - P]
        if not (xh == xh and xl == xl):
            return None
        leg = xh - xl
        if leg < self.LEG * self.open:
            return None
        up = self.rlo_i[i - P] < self.rhi_i[i - P]
        if up and fs > xh + self.BUF and mx <= xh + self.BUF and mn >= xh - self.RET * leg:
            return "CE", f"second leg up: leg {leg:.0f}, pause {(i - self.rhi_i[i - P]) // 60} min, gave back {xh - mn:.0f}"
        if not up and fs < xl - self.BUF and mn >= xl - self.BUF and mx <= xl + self.RET * leg:
            return "PE", f"second leg down: leg {leg:.0f}, pause {(i - self.rlo_i[i - P]) // 60} min, gave back {mx - xl:.0f}"
        return None


class SQ2(Base):
    """Contraction then expansion with the day.
    The box is the W seconds that ended G seconds ago; it is tight (range <= C x the median range of the day's completed
    15-minute blocks, at least 3 of them); the day has a direction (the price is M0 x open away from the open); buy the
    first second the price is BUF beyond the box on the day's side (it was not in the last G seconds). One signal per
    side per REARM seconds."""
    NAME = "sq2"
    W = 900
    G = 60
    C = 0.6
    M0 = 0.0015
    BUF = 1.0
    REARM = 900
    WINS = (60,)

    def _idea_reset(self, D):
        self.box = Roll(self.W)
        self.last_sig = {"CE": -10 ** 9, "PE": -10 ** 9}
        self._nb, self._typ = -1, np.nan

    def _idea_tick(self, r, D, fs):
        q = r - 1 - self.G
        if q >= 0:
            v = self.fsa[q]
            if v == v:
                self.box.push(q, v)

    def _signal(self, i, D, holding):
        nb = len(self.blocks)
        if nb < 3:
            return None
        if nb != self._nb:
            self._nb, self._typ = nb, float(np.median(self.blocks))
        b = self.box.ext(i - self.G)
        rc = self.roll[self.G].ext(i)
        if b is None or rc is None:
            return None
        bh, bl = b
        if bh - bl > self.C * self._typ:
            return None
        fs = self.fs
        mv = fs - self.open
        m0 = self.M0 * self.open
        side = None
        if mv >= m0 and fs > bh + self.BUF and rc[0] <= bh + self.BUF:
            side = "CE"
        elif mv <= -m0 and fs < bl - self.BUF and rc[1] >= bl - self.BUF:
            side = "PE"
        if side is None or i - self.last_sig[side] < self.REARM:
            return None
        self.last_sig[side] = i
        return side, f"box {bh - bl:.0f} pts (typical {self._typ:.0f}) broken, day {mv:+.0f}"


V2 = [NH2, L22, SQ2]
