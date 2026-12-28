"""A failed range break confirmed by two executable premium moves and the future.

This is a signal source only. Summit never buys its trades. Use the existing
council adapter for pending fills, eligibility and non-overlapping events.
"""
import numpy as np

from .rev_fbreak import Strategy as Failure


class Strategy(Failure):
    SL, TP, HOLD = .10, .20, 1800
    p = {"sl": SL, "hold": HOLD}

    @staticmethod
    def confirmed(D, i, strike, side, sign):
        a = D.col.get((int(strike), side))
        b = D.col.get((int(strike), "CE" if side == "PE" else "PE"))
        if a is None or b is None or not D.fwd_fresh[i-15]:
            return False
        for j in (a, b):
            for r in (i-15, i):
                if not (0 <= D.age[r, j] <= 2 and 0 < D.bid[r, j] <= D.ask[r, j]):
                    return False
        return (D.bid[i, a] > D.ask[i-15, a] and D.ask[i, b] < D.bid[i-15, b]
                and sign * (D.fut[i] - D.fut[i-15]) < 0)

    def on_second(self, i, D, pos):
        if self.day != D.day:
            self.day = D.day
            self.armed = None
            self.last_exit = -10000
            self.used = set()
        if pos is not None:
            self.armed = None
            if i >= D.i_at(15, 20):
                return ("SELL", "flatten")
            return self._exit(i, D, pos)
        if i < 900 or not D.fwd_fresh[i] or i >= D.i_at(15, 20):
            return
        f = float(D.fwd[i])
        if self.armed:
            sign, level, at, scale, excursion = self.armed
            excursion = max(excursion, sign * (f - level))
            self.armed = (sign, level, at, scale, excursion)
            if i - at > 180:
                self.armed = None
                return
            if sign * (f - level) > -.5 * scale:
                return
            self.armed = None
            side = "PE" if sign == 1 else "CE"
            k = self._pick(i, D, side)
            if k is not None and self.confirmed(D, i, k, side, sign):
                return ("BUY", k, side, f"reclaim {level:.1f} excursion {excursion:.1f} in {i-at}s scale {scale:.1f}")
            return
        if i % 5:
            return
        fresh = D.fwd_fresh[i-900:i]
        if np.count_nonzero(fresh) < 810:
            return
        old = D.fwd[i-900:i][fresh]
        diff = np.diff(D.fwd[i-900:i:15])
        diff = diff[np.isfinite(diff)]
        if len(diff) < 48:
            return
        scale = max(3., float(np.median(abs(diff))) * 1.4826)
        for sign, level in ((1, float(old.max())), (-1, float(old.min()))):
            key = (sign, round(level / 5))
            if sign * (f - level) >= .5 * scale and key not in self.used:
                self.armed = (sign, level, i, scale, sign*(f-level))
                self.used.add(key)
                break
