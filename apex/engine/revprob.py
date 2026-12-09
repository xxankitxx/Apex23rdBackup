"""7 Dec 2026 (owner: "attach a probability for winning 5 % and 10 % to the event with all the mathematics that you
can apply ... top-notch correct").

What is estimated, for an option bought at the ask now and followed for 30 minutes on the bid:
    win5  = +5 % of the price paid is touched before -5 %        lose5  = -5 % first
    win10 = +10 % before -10 %                                    lose10 = -10 % first
(the rest is "neither inside 30 minutes").

Two layers.
1. STRUCTURE (no fitting). The bid must rise  e*x + spread  for the target and fall only  e*x - spread  for the stop
   (e = ask paid, x = 5 or 10 %): the spread is paid twice on the way up and not at all on the way down. Those premium
   distances become index points through the option's delta and gamma (reach.need_points); time decay is a steady push
   against the buyer (theta per minute / delta). The chance that a random walk with that push touches the target
   before the stop inside 30 minutes is the two-barrier first-passage formula (reach.first_passage). It is worked out
   twice: with the index speed the option's own implied volatility says, and with the speed the index has actually
   shown over the last 30 minutes.
2. CALIBRATION (fitted on the tapes, research/reprice7dec/prob_fit.py). A logistic regression takes the two
   structural answers (as log-odds) and a few plain facts (call or put, expiry day, price, spread, realised against
   implied speed, time of day, and whether this is a sat-still / came-back event and how large) and corrects them
   to what actually happened. Its rare extreme numbers were wrong on left-out days, so the model only speaks inside
   the range where it was checked 300+ times (p_min..p_max, about 25 to 65 %) and marks a number held at that edge.
   It is fitted with every day left out in turn, so the reliability table that travels with
   the model is out-of-sample; the band on each number comes from refitting on resampled days.
The model file is data/learning/premium_prob.json. Without it nothing is shown: a probability is never made up."""
import json
import math

import numpy as np

from .. import greeks
from . import reach

HOLD_MIN = 30.0
TARGETS = ("win5", "lose5", "win10", "lose10")
FEATS = ("l_iv", "l_rv", "put", "dte0", "log_px", "spread_pct", "log_rv_iv", "tod", "sat", "away", "tight", "extra_pct", "both_up")
MIN_PER_YEAR = 365.0 * 375.0        # the convention greeks.theta_min uses: a year's decay spread over trading minutes


def _logit(p):
    p = min(max(float(p), 0.005), 0.995)
    return math.log(p / (1.0 - p))


def structure(side, mid, spread, F, K, T, sig_pts, x):
    """(P target first, P stop first, P neither) for a +x / -x move of the price paid, from the first-passage formula
    alone. sig_pts = index points per root-minute. None when the option cannot be priced."""
    call = side == "CE"
    if not (mid and mid > 0.5 and F and T and T > 0 and sig_pts and sig_pts > 0):
        return None
    spread = max(float(spread or 0.0), 0.0)
    e = mid + 0.5 * spread
    iv = float(greeks.implied_vol(np.array([mid]), F, np.array([K]), T, call)[0])
    if not math.isfinite(iv) or iv <= 0:
        return None
    g = greeks.greeks(F, np.array([K]), T, np.array([iv]), np.array([call]))
    delta, gamma, theta = float(g["delta"][0]), float(g["gamma"][0]), float(g["theta_min"][0])
    if not (math.isfinite(delta) and abs(delta) > 0.02):
        return None
    up, dn = e * x + spread, max(e * x - spread, 0.25 * e * x)
    a = reach.need_points(up, delta, gamma, True)
    b = reach.need_points(dn, delta, gamma, False)
    if not a or not b:
        return None
    mu = theta / abs(delta)                               # index points a minute the buyer loses to decay (negative)
    r = reach.first_passage(a, b, sig_pts, HOLD_MIN, mu)
    return None if r is None else (r[0], r[1], r[2], iv)


def features(side, mid, spread, F, K, T, rv, m, dte, src="base", rng=None, extra=None, vol=None, basis=None):
    """the model's inputs for one option at one minute, per target. rv = realised index speed (points per root-minute,
    last 30 minutes), m = minute of the session (0 = 09:15), src = "sat" / "away" / "base". None when not priceable."""
    out = {}
    iv = None
    for x, tag in ((0.05, "5"), (0.10, "10")):
        s0 = structure(side, mid, spread, F, K, T, 1.0, x)       # only to get the implied volatility
        if s0 is None:
            return None
        iv = s0[3]
        sig_iv = iv * F / math.sqrt(MIN_PER_YEAR)
        sig_rv = rv if (rv is not None and math.isfinite(rv) and rv > 0) else sig_iv
        a, b = structure(side, mid, spread, F, K, T, sig_iv, x), structure(side, mid, spread, F, K, T, sig_rv, x)
        if a is None or b is None:
            return None
        common = dict(put=float(side == "PE"), dte0=float(dte == 0), log_px=math.log(max(mid, 1.0)),
                      spread_pct=100.0 * max(float(spread or 0.0), 0.0) / mid, log_rv_iv=math.log(sig_rv / sig_iv),
                      tod=float(m) / 375.0, sat=float(src == "sat"), away=float(src == "away"),
                      tight=float(src == "sat" and rng is not None and rng < 6.0),
                      extra_pct=(100.0 * float(extra) / mid if (src != "base" and extra is not None) else 0.0),
                      both_up=float(src != "base" and vol is not None and basis is not None and vol >= 2 and basis >= 2))
        out["win" + tag] = dict(common, l_iv=_logit(a[0]), l_rv=_logit(b[0]), struct=a[0])
        out["lose" + tag] = dict(common, l_iv=_logit(a[1]), l_rv=_logit(b[1]), struct=a[1])
    out["iv"] = iv
    return out


def no_event(f):
    """the same option at the same minute with no event (for the comparison line)."""
    return {t: dict(f[t], sat=0.0, away=0.0, tight=0.0, extra_pct=0.0, both_up=0.0) for t in TARGETS}


class Model:
    def __init__(self, d):
        self.d = d
        self.t = {}
        for t in TARGETS:
            w = d["targets"][t]
            self.t[t] = (np.array(w["mean"]), np.array(w["sd"]), np.array(w["coef"]), np.array(w["boot"]),
                         float(w.get("p_min", 0.0)), float(w.get("p_max", 1.0)))

    @classmethod
    def load(cls, path):
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            return cls(d) if d.get("ok") and d.get("feats") == list(FEATS) else None
        except (OSError, ValueError, KeyError):
            return None

    def _p(self, t, f):
        mean, sd, coef, boot, pmin, pmax = self.t[t]
        z = np.r_[1.0, (np.array([f[k] for k in FEATS]) - mean) / sd]
        sgm = lambda v: np.clip(1.0 / (1.0 + np.exp(-v)), pmin, pmax)      # never outside the range checked 300+ times
        p = float(sgm(z @ coef))
        b = sgm(boot @ z) if len(boot) else np.array([p])
        raw = float(1.0 / (1.0 + np.exp(-(z @ coef))))
        return p, float(np.quantile(b, 0.05)), float(np.quantile(b, 0.95)), bool(raw < pmin or raw > pmax)

    def predict(self, f):
        """f = features(...). {target: {p, lo, hi, base, struct}} with p in 0..1; base = the same option, no event."""
        if f is None:
            return None
        nb = no_event(f)
        out = {}
        for t in TARGETS:
            p, lo, hi, edge = self._p(t, f[t])
            out[t] = {"p": p, "lo": lo, "hi": hi, "base": self._p(t, nb[t])[0], "struct": f[t]["struct"], "edge": edge}
        for x in ("5", "10"):                              # win and lose cannot add to more than 1
            s = out["win" + x]["p"] + out["lose" + x]["p"]
            if s > 1.0:
                for t in ("win" + x, "lose" + x):
                    for k in ("p", "lo", "hi"):
                        out[t][k] /= s
        return out

    def reliability(self, t, p):
        """the out-of-sample row of the reliability table that p falls in: {lo, hi, n, said, happened} or None."""
        for r in self.d["targets"][t].get("reliability", []):
            if r["lo"] <= p < r["hi"]:
                return r
        return None
