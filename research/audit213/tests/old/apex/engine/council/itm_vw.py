"""itm_vw (5 Dec 2026, shadow, owner: "Yes, build it"): on EXPIRY DAYS, buy with the in-the-money options and the
future when both sit on the same side of their own VWAP.

The reading, at each minute's last second (rows <= i only):
  ITM call = the call whose strike is 100 to 150 points under the forward; ITM put = the put 100 to 150 over it.
  UP    the ITM call's last price is above its own day VWAP (the exchange's average traded price), the ITM put's is
        below its own, and the future is above its session VWAP.
  DOWN  the mirror.
The first minute the reading is UP after a minute it was not: buy a CALL. DOWN: buy a PUT. Strike: the champion's
picker. Exits: c20_9y's ladder unchanged. Expiry day (the contract's last session) only; on other days no entry.

Evidence (research/itm5dec, memory itm-study-5dec), all of it stated because it is thin:
  101 expiry days of REAL option one-minute bars (14 Nov 2024 to 13 Oct 2026): 862 trades, 71 % lost, +1.05 % a trade,
  day sum +1,155 (+661 / +494 by halves), 47 days up and 54 down; the other side at the same minutes +88 with halves
  of opposite sign. One of three books looked at there (the other two did not hold), minute bars, not live fills.
  372 NORMAL sessions of the same bars: it loses (-466), which is why this book trades expiry days only.
  31 recorded sessions per second, every day: +221 on 185 trades, 62 % lost (in-sample).
A shadow book in no pool: it trades on paper beside the others and the account never sees it.
"""
import numpy as np

from . import c20_9y as _y
from .fade import _MinuteClock
from .thr_d1 import days_to_expiry

N = dict(FIRST=1, LAST=344, ITM=100.0, STEP=50.0)


def reading(i, D):
    """+1 / -1 / 0, or None when a price it needs is missing."""
    f, fut = D.fwd[i], D.fut[i]
    fvw = getattr(D, "fvw", None)
    avg = getattr(D, "avg", None)
    if fvw is None or avg is None or not (np.isfinite(f) and np.isfinite(fut) and np.isfinite(fvw[i]) and fvw[i] > 0):
        return None
    jc = D.col.get((int(np.floor(f / N["STEP"]) * N["STEP"] - N["ITM"]), "CE"))
    jp = D.col.get((int(np.ceil(f / N["STEP"]) * N["STEP"] + N["ITM"]), "PE"))
    if jc is None or jp is None:
        return None
    c, ca, p, pa = float(D.ltp[i, jc]), float(avg[i, jc]), float(D.ltp[i, jp]), float(avg[i, jp])
    if not (c > 0 and ca > 0 and p > 0 and pa > 0):
        return None
    if c > ca and p < pa and fut > fvw[i]:
        return 1
    if c < ca and p > pa and fut < fvw[i]:
        return -1
    return 0


class _ItmMixin(_MinuteClock):
    def _iv_reset(self, D):
        self.iv_dte = days_to_expiry(D.day, D.expiry)    # raises on a bad expiry: the marker below stays unset
        self._iv_day = D.day
        self.iv_state = 0
        self.iv_log = []                                 # (row, side, taken)
        self._mn = None

    def on_second(self, i, D, pos):
        sig = super().on_second(i, D, pos)               # the champion: its own state and, while holding, its exits
        if getattr(self, "_iv_day", None) != D.day:
            self._iv_reset(D)
        if self.iv_dte != 0:
            return sig if pos is not None else None
        edge = None
        if self._minute_due(i) and N["FIRST"] <= (i + 1) // 60 - 1 <= N["LAST"]:
            s = reading(i, D)
            if s is not None:
                if s != 0 and s != self.iv_state:
                    edge = "CE" if s > 0 else "PE"
                    self._iv_line = f"ITM VWAP {'up' if s > 0 else 'down'}: ITM call and put and the future on one side of their VWAPs"
                self.iv_state = s
        if pos is not None:
            if edge:
                self.iv_log.append((int(i), edge, False))
            return sig
        if edge is None:
            return None                                  # the champion's own entry is not this book's
        p = self.p
        k = None
        if p["t0"] <= D.hm[i] < p["t1"] and i - self.last_exit >= p["cool"]:
            k = self._pick(i, D, edge, 40.0, p["hold"] / 60.0 * 0.5)
        self.iv_log.append((int(i), edge, k is not None))
        if k is None:
            return None
        self.best = None
        self._buy_v = 40.0
        return ("BUY", k, edge, self._iv_line)


class Strategy(_ItmMixin, _y.Strategy):
    pass
