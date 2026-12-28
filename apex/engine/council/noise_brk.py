"""noise_brk (2 Dec 2026, shadow, owner: "Yes, build shadow"): the noise-area breakout of Zarattini, Aziz and
Barbon (2024, "Beat the Market", SPY), as an option buy.

The band: for each minute of the day, the average distance of price from the day's open at that minute over the last
14 sessions (a share of the open). Today's band is max(open, yesterday's close) x (1 + that) above and
min(open, yesterday's close) x (1 - that) below. Price outside the band has moved more than is usual by that time of
day: buy WITH it. It re-arms when price is back inside or crosses to the other side.

Evidence (research/published/pub1.py, pub2.py, pub6.py; memory published-strategies-test-1dec):
  four years, 1-minute bars, model option, normal days: +0.60 % a trade before 2025 (820 trades), +0.95 % after (713)
  372 normal sessions on REAL option minute bars (Nov 2024 to 16 Oct 2026): 771 trades, 33 % winners, +0.76 % a trade,
  day sum +585 (+213 / +372 by halves), 7 of 9 quarters up; with the account's same-side rule 416 trades, +1.56 %
  AGAINST: the 29 recorded sessions per second made about zero (+8), and filling the leader's account lowered it;
  about two trades in three lose; the result is about 1.6 standard errors from zero. A lead, not an edge.
A shadow book in no pool: it trades on paper beside the others and the account never sees it.

Rule (normal days only): at each minute's last second, minutes 5 to 344 of the session, read the smoothed forward
against the band of that minute. First reading above: buy a CALL; below: buy a PUT; no second buy on the same side
until a reading inside the band or on the other side. Strike: the champion's picker. Exits: c20_9y's ladder
unchanged. Rows <= i only. The band is read once a day from data/learning/noise_band.json (written each night by
research/conductor/noise_band.py); with no band for the day the book makes no entry and says why once.
"""
import json
import os

import numpy as np

from ... import config
from . import c20_9y as _y
from .fade import _MinuteClock
from .thr_d1 import days_to_expiry

PATH = os.path.join(config.LEARN_DIR, "noise_band.json")
N = dict(FIRST=5, LAST=344, MIN_DAYS=14, MAX_AGE_DAYS=6, OPEN_BY=300)   # OPEN_BY: a first forward later than this (s) is not the open


def band_for(day, path=None):
    """(band, why): band = {"prof": 375 floats, "pc": yesterday's close} for session `day`, or None with the reason.
    The file holds a band per past session (for a replay of that session) and "next", made after session asof for the
    one that follows it: used only for a later day and only while it is fresh."""
    path = PATH if path is None else path
    try:
        with open(path, encoding="utf-8") as fh:
            J = json.load(fh)
    except (OSError, ValueError):
        return None, "no band file"
    b = (J.get("days") or {}).get(str(day))
    if b is None:
        nx = J.get("next") or {}
        asof = str(nx.get("asof") or "")
        if not asof or asof >= str(day):
            return None, "no band for this day"
        try:
            age = (np.datetime64(str(day)) - np.datetime64(asof)).astype(int)
        except ValueError:
            return None, "band date unreadable"
        if age > N["MAX_AGE_DAYS"]:
            return None, f"band is {age} days old (made after {asof})"
        b = nx
    try:
        prof = np.asarray(b["prof"], float); pc = float(b["pc"])
    except (KeyError, TypeError, ValueError):
        return None, "band unreadable"
    if prof.ndim != 1 or len(prof) < N["LAST"] + 1 or not np.isfinite(prof[: N["LAST"] + 1]).all() or not pc > 0 \
            or int(b.get("n_days") or 0) < N["MIN_DAYS"]:
        return None, "band incomplete"
    return {"prof": prof, "pc": pc}, None


class _NoiseMixin(_MinuteClock):
    BAND = None                                          # a test may point this at its own file

    def _nb_reset(self, D):
        self.nb_dte = days_to_expiry(D.day, D.expiry)    # raises on a bad expiry: the marker below stays unset
        self._nb_day = D.day
        self.nb_band, self.nb_why = band_for(D.day, self.BAND)
        self.nb_open = None                              # the day's first forward
        self.nb_state = 0                                # +1 above the band, -1 below, 0 inside
        saved = (getattr(self, "ctl", None) or {}).get("nb")        # 25 Dec: a restart keeps the day's open and side
        if saved and saved[0] == D.day:
            self.nb_open, self.nb_state = float(saved[1]), int(saved[2])
        self.nb_log = []                                 # (row, side, taken)
        self._mn = None                                  # the minute clock starts again each day

    def _nb_save(self, D):
        if getattr(self, "ctl", None) is not None:
            self.ctl["nb"] = [D.day, self.nb_open, self.nb_state]

    def on_second(self, i, D, pos):
        sig = super().on_second(i, D, pos)               # the champion: its own state and, while holding, its exits
        if getattr(self, "_nb_day", None) != D.day:
            self._nb_reset(D)
        if self.nb_dte < 1 or self.nb_band is None:
            return sig if pos is not None else None
        f = self.fs[i]
        edge = None
        due = self._minute_due(i)                        # every second: a missed minute close is read once, late
        if np.isfinite(f):
            if self.nb_open is None:
                if i > N["OPEN_BY"]:
                    self.nb_band, self.nb_why = None, "the day's opening forward was not seen"
                    return sig if pos is not None else None
                self.nb_open = float(f)
                self._nb_save(D)
            b = (i + 1) // 60 - 1                        # the minute that has just closed
            if due and N["FIRST"] <= b <= N["LAST"]:
                w = float(self.nb_band["prof"][b]); pc = self.nb_band["pc"]
                up = max(self.nb_open, pc) * (1.0 + w); dn = min(self.nb_open, pc) * (1.0 - w)
                s = 1 if f > up else -1 if f < dn else 0
                if s != 0 and s != self.nb_state:
                    edge = "CE" if s > 0 else "PE"
                    self._nb_line = f"NOISE BREAK {'up' if s > 0 else 'down'}: {f:.0f} outside {dn:.0f}-{up:.0f}"
                self.nb_state = s
                self._nb_save(D)
        if pos is not None:
            if edge:
                self.nb_log.append((int(i), edge, False))
            return sig
        if edge is None:
            return None                                  # the champion's own entry is not this book's
        p = self.p
        k = None
        if p["t0"] <= D.hm[i] < p["t1"] and i - self.last_exit >= p["cool"]:
            k = self._pick(i, D, edge, 40.0, p["hold"] / 60.0 * 0.5)
        self.nb_log.append((int(i), edge, k is not None))
        if k is None:
            return None
        self.best = None
        self._buy_v = 40.0
        return ("BUY", k, edge, self._nb_line)


class Strategy(_NoiseMixin, _y.Strategy):
    pass
