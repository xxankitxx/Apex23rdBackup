"""Research candidate, 20 Nov: protect smaller normal-day gains.

Same entries and original exit priority as c20_9y. Arm at 5% on a 20-second
smoothed executable bid, retain 60% of that smoothed peak gain. Parameters
borrow the existing forecast barrier and PGB smoothing/retention; no search.
Expiry behavior is unchanged. Not a member of the active Conductor pool.
"""
import math

from . import c20_9y as _y
from ... import config


def profit_retention(state, bid, ask, age, entry, now):
    """Causal, position-local update. A gap restarts smoothing, not the peak.

    Repeated timestamps cannot fabricate persistence. A stale/crossed quote
    neither raises the peak nor triggers a sale. The adapter supplies fills.
    """
    values = (bid, ask, age, entry, now)
    if not all(v is not None and math.isfinite(float(v)) for v in values):
        return False
    if bid <= 0 or entry <= 0 or ask < bid or not 0 <= age <= config.EXIT_QUOTE_STALE_S:
        return False
    last = state.get("pr_t")
    if last is not None and now <= last:
        return False
    previous = state.get("pr_sb")
    if previous is None or last is None or now - last > 2:
        smooth = float(bid)
    else:
        smooth = previous + (bid - previous) * (1 - (19 / 20) ** (now - last))
    peak = max(state.get("pr_peak", smooth), smooth)
    state.update(pr_t=float(now), pr_sb=smooth, pr_peak=peak)
    gain = peak / entry - 1
    return gain >= .05 and smooth <= entry * (1 + .60 * gain)


class Strategy(_y.Strategy):
    def on_second(self, i, D, pos):
        signal = super().on_second(i, D, pos)
        if pos is None or signal is not None or D.dte0:
            return signal
        state = pos.get("st")
        if state is None:
            if getattr(self, "_pr_position", None) != pos["i_in"]:
                self._pr_position, self._pr_state = pos["i_in"], {}
            state = self._pr_state
        j = pos["j"]
        if profit_retention(state, float(D.bid[i, j]), float(D.ask[i, j]),
                            float(D.age[i, j]), pos["entry"], float(D.T[i])):
            self._mark_last(i, D, pos)
            return self._x(i, "PR5")
        return None
