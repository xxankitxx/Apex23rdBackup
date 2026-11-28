"""Scratch strategy classes of agent a13_fade (never imported by the engine).

ThrSisAny / ThrHwAny: the engine's own thrust books (apex/engine/council/thr_d1.py) with ONE change: the
"session before expiry only" switch is removed, so the same thrust entry is read on every session. Everything else
(the 8-point 60-second thrust of both sister indices / of the heavyweight basket, one per side per 10 minutes, the
champion's strike pick and exits) is inherited unchanged. Used to ask: does "a thrust when the account has been idle
for an hour" hold on the days the thrust books never traded?

OrbFadeAny / Fade20Any / Fade60Any: the engine's fades with the day-type switch removed in the same way.
"""
from apex.engine.council import thr_d1, orbfade, fade


class ThrSisAny(thr_d1.SisStrategy):
    def _thr_reset(self, D):
        super()._thr_reset(D)
        self.real_dte = self.thr_dte
        self.thr_dte = 1                      # the only change: every session counts as the session before expiry


class ThrHwAny(thr_d1.HwStrategy):
    def _thr_reset(self, D):
        super()._thr_reset(D)
        self.real_dte = self.thr_dte
        self.thr_dte = 1


class OrbFadeAny(orbfade.Strategy):
    def _of_reset(self, D):
        super()._of_reset(D)
        self.real_dte = self.of_dte
        self.of_dte = 1                       # the only change: expiry days are traded too


class Fade20Any(fade.Fade20):
    def _fd_reset(self, D):
        super()._fd_reset(D)
        self.real_dte = self.fd_dte
        self.fd_dte = 1


class Fade60Any(fade.Fade60):
    def _fd_reset(self, D):
        super()._fd_reset(D)
        self.real_dte = self.fd_dte
        self.fd_dte = 1
