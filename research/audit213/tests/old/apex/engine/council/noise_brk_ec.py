"""ec_noise_brk (12 Dec 2026, shadow sister of noise_brk; owner: "Yes, build both"; docs/129 section 5).

The Breakout book with one more sale: a trade that is EC["DROP"] under its entry at the bid inside its first
EC["WITHIN"] seconds is sold ("EARLY_CUT"). Every other exit is noise_brk's and is checked first.

Why: of 630 exit settings tried on the per-second price of every trade of today's account (36 counted days), this is
the one family that touched no winning trade: on all 66 of noise_brk's own trades it changed 0 winners and made 12
losing trades smaller (book total +35.1 -> +90.1), in both halves, on replayed and on live days. It does not lower the
NUMBER of losing trades. It was picked on the days it is measured on and 52 of the 66 trades are stand-in trades, so
it runs here as a shadow book on live fills; the account still copies noise_brk.
"""
import numpy as np

from . import noise_brk as _nb

EC = dict(WITHIN=180, DROP=0.07)


class _EarlyCutMixin:
    def on_second(self, i, D, pos):
        sig = super().on_second(i, D, pos)
        if pos is None or sig is not None:
            return sig
        b = D.bid[i, pos["j"]]
        if not np.isfinite(b) or not b > 0:
            return None
        if D.T[i] - D.T[pos["i_in"]] <= EC["WITHIN"] and float(b) / pos["entry"] - 1.0 <= -EC["DROP"]:
            self._mark_last(i, D, pos)
            return self._x(i, "EARLY_CUT")
        return None


class Strategy(_EarlyCutMixin, _nb.Strategy):
    pass
