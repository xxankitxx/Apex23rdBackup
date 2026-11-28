"""ideas3: one-step neighbours of the four ideas that did not clear the bar, to show whether a near-by setting would
have (it would not be chosen even then: this is a robustness look, and every variant is counted).
Each class changes ONE thing against its parent; the parent's docstring is the definition."""
from ideas import VR, H1
from ideas2 import NH2, L22


class NH2a(NH2):
    NAME = "nh2_from11"          # from 11:00 instead of 12:00
    T0 = 105 * 60


class NH2b(NH2):
    NAME = "nh2_age20"           # the high must have stood 20 minutes
    AGE = 1200
    WINS = (1200,)


class NH2c(NH2):
    NAME = "nh2_noearly"         # without "the opposite extreme was set in the first hour"
    EARLY = 10 ** 9


class L22a(L22):
    NAME = "l22_p10"             # a 10-minute pause
    PAUSE = 600
    WINS = (600,)


class L22b(L22):
    NAME = "l22_p30"             # a 30-minute pause
    PAUSE = 1800
    WINS = (1800,)


class L22c(L22):
    NAME = "l22_ret25"           # the pause gave back at most a quarter of the leg
    RET = 0.25


class VRa(VR):
    NAME = "vr_share85"          # the day lived 85 % on one side of the average
    SHARE = 0.85


class VRb(VR):
    NAME = "vr_5min"             # the failed break lasted at least five minutes
    DMIN_S = 300


class H1a(H1):
    """re-arms: a side may fire again after the price has been back inside the first-hour range for 20 minutes."""
    NAME = "h1_rearm"

    def _idea_reset(self, D):
        super()._idea_reset(D)
        self._in = {"CE": 0, "PE": 0}

    def _signal(self, i, D, holding):
        if i >= 3600:
            fs = self.fs
            self._in["CE"] = self._in["CE"] + 1 if fs < self.n_h1 else 0
            self._in["PE"] = self._in["PE"] + 1 if fs > self.n_l1 else 0
            for s in ("CE", "PE"):
                if self.done[s] and self._in[s] >= 1200:
                    self.done[s] = False
        return super()._signal(i, D, holding)


class H1b(H1):
    """the sisters need only be on the trade's side of their own day open (a looser agreement)."""
    NAME = "h1_loose"

    def _signal(self, i, D, holding):
        if i < 3600:
            return None
        fs = self.fs
        b, g = D.bnf[i], D.fin[i]
        if fs > self.n_h1 + self.BUF and not self.done["CE"] and b > self.b_open and g > self.f_open:
            self.done["CE"] = True
            return "CE", f"first-hour high {self.n_h1:.0f} broken, sisters above their opens"
        if fs < self.n_l1 - self.BUF and not self.done["PE"] and b < self.b_open and g < self.f_open:
            self.done["PE"] = True
            return "PE", f"first-hour low {self.n_l1:.0f} broken, sisters below their opens"
        return None


SET_A = [NH2a, NH2b, NH2c, L22a, L22b]
SET_B = [L22c, VRa, VRb, H1a, H1b]
