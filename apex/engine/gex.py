"""
Dealer gamma map (D-062): where option-market-maker hedging should dampen a move and
where it should amplify it, from the REST option chain's open interest.

Idea (the concept is standard; written here from scratch against our own chain):
  gamma exposure per strike = gamma x open interest x F^2 x 1 %
  calls count +, puts count - (dealers are ASSUMED long calls / short puts against the public)
  balance > 0  -> hedging buys dips and sells rallies (moves dampen, spikes fade)
  balance < 0  -> hedging sells dips and buys rallies (moves amplify, spikes can run)
  flip level   -> the futures price at which the net exposure changes sign

HONESTY NOTES
  * The dealer sign is an assumption, and on Nifty - where retail buys the options - it may be
    wrong. So this is an ADVISOR only: shown, logged on every trade as a would-have verdict, and
    it earns a vote only through the learning loop (D-033), like every other advisor.
  * Open interest units in the REST payload are not relied on: the outputs are LOCATIONS (flip,
    walls, max pain) and a unit-free BALANCE in [-1, +1] = net / gross. No rupee figures.
  * Gamma per strike uses that strike's live implied vol where we have it (the subscribed band),
    otherwise the ATM vol: skew outside the band is ignored.
  * Only the nearest weekly expiry's OI is in the chain payload; the next week is not included.
"""

import numpy as np

from .. import config, greeks

GRID_PCT = 0.03          # scan hypothetical futures prices +-3 % for the flip level
GRID_N = 61
STALE_X = 3.0            # a map older than this many chain polls gives no verdict
MIN_STRIKES = 6          # fewer usable strikes than this -> no verdict


def _gamma(F, ks, T, iv):
    """Only the gamma component of greeks.greeks, in the same arithmetic order."""
    # Keep the original invalid-IV treatment and any strict error behavior
    # (even an unused delta or theta can raise under np.errstate).
    errors = np.geterr()
    if (iv.dtype != np.float64 or not np.isfinite(iv).all() or errors["under"] != "ignore"
            or any(mode not in ("ignore", "warn") for mode in errors.values())):
        return greeks.greeks(F, ks, T, iv, np.ones_like(ks, dtype=bool))["gamma"]
    ks = np.asarray(ks, dtype=float)
    T = np.asarray(T, dtype=float)
    sqT = np.sqrt(np.maximum(T, 1e-8))
    d1 = (np.log(F / ks) + 0.5 * iv * iv * T) / (iv * sqT)
    return greeks.npdf(d1) / (F * iv * sqT)


class GexMap:
    def __init__(self):
        self.key = None            # (chain version, rounded spot) of the last computation
        self.v = {"ok": False, "why": "waiting for the option chain"}
        self.built_s = None        # market time the current chain version was first mapped
        self._chain_v = None       # chain version behind self.v
        self.now_s = None          # market time of the latest update() call

    # ── pure computation ────────────────────────────────────────────────────
    @staticmethod
    def _net_at(F_hyp, ks, ce_oi, pe_oi, T, iv, F_ref):
        """Net signed gamma exposure at one price or the entire grid (strike/IV/OI held fixed)."""
        # A contiguous strike row per hypothetical price keeps each reduction and
        # the subsequent multiplications in the same order as the scalar scan.
        grid = np.atleast_1d(F_hyp)
        vols = np.broadcast_to(iv, (len(grid), len(ks)))  # greeks indexes by the invalid-IV mask
        gm = _gamma(grid[:, None], ks, T, vols)
        gm = np.nan_to_num(gm, copy=False, nan=0.0)
        net = np.sum(gm * (ce_oi - pe_oi), axis=1) * grid * grid * 0.01
        return float(net[0]) if np.ndim(F_hyp) == 0 else net

    @staticmethod
    def _payoffs(ks, ce, pe):
        # One row per settlement strike. Bound the temporary arrays for dense
        # chains and keep call and put sums separate, including at exact ties.
        pay = np.empty(len(ks))
        for i in range(0, len(ks), 64):
            s = ks[i:i + 64, None]
            pay[i:i + 64] = (np.sum(ce * np.maximum(s - ks, 0), axis=1)
                             + np.sum(pe * np.maximum(ks - s, 0), axis=1))
        return pay

    def compute(self, oi, expiry_iso, now_dt, F, iv_by_strike, atm_iv):
        """oi = {"25200": {"call": n, "put": n}}; F = futures/forward; returns the view dict."""
        if not oi or not F or not np.isfinite(F) or not atm_iv:
            return {"ok": False, "why": "no chain / forward / IV yet"}
        T = greeks.years_to_expiry(expiry_iso, now_dt)
        # Resolve each canonical strike once, before converting to NumPy.
        # Still parse every call before any puts, including out-of-band rows.
        strikes = sorted(map(float, oi))
        keys, calls = [], []
        for k in strikes:
            key = str(int(k))
            keys.append(key)
            calls.append(float(oi[key].get("call", 0.0) or 0.0))
        ks, ce = np.array(strikes), np.array(calls)
        pe = np.array([float(oi[key].get("put", 0.0) or 0.0) for key in keys])
        keep = (np.abs(ks - F) <= 20 * config.STRIKE_STEP) & ((ce + pe) > 0)
        if keep.sum() < MIN_STRIKES:
            return {"ok": False, "why": "too few strikes with open interest"}
        ks, ce, pe = ks[keep], ce[keep], pe[keep]
        iv = np.array([iv_by_strike.get(float(k)) or atm_iv for k in ks], dtype=float)
        iv = np.where(np.isfinite(iv) & (iv > 0.01), iv, atm_iv)

        gm = np.nan_to_num(_gamma(F, ks, T, iv), copy=False, nan=0.0)
        scale = F * F * 0.01
        cg, pg = gm * ce * scale, gm * pe * scale          # positive magnitudes
        net_k = cg - pg
        gross, net = float(cg.sum() + pg.sum()), float(net_k.sum())
        balance = net / gross if gross > 0 else 0.0

        # walls: gamma falls off fast away from the forward, so "largest exposure" alone would
        # always pick the nearest strike. A wall must first be an OPEN-INTEREST standout on its
        # side (>= 1.5 x the mean of that side), and among those the largest exposure wins.
        up, dn = ks > F, ks < F

        def wall(side, oi_side, g_side):
            if not side.any():
                return None
            stand = side & (oi_side >= 1.5 * oi_side[side].mean()) & (g_side > 0)
            return float(ks[stand][np.argmax(g_side[stand])]) if stand.any() else None
        call_wall, put_wall = wall(up, ce, cg), wall(dn, pe, pg)

        # flip: scan hypothetical futures prices, take the sign change nearest the current price
        grid = F * (1.0 + np.linspace(-GRID_PCT, GRID_PCT, GRID_N))
        tot = self._net_at(grid, ks, ce, pe, T, iv, F)
        flip = None
        sc = np.where(np.sign(tot[:-1]) * np.sign(tot[1:]) < 0)[0]
        if sc.size:
            j = sc[np.argmin(np.abs(grid[sc] - F))]
            x0, x1, y0, y1 = grid[j], grid[j + 1], tot[j], tot[j + 1]
            flip = float(x0 - y0 * (x1 - x0) / (y1 - y0))

        # max pain: strike where the total intrinsic paid to option holders is smallest
        pay = self._payoffs(ks, ce, pe)
        pain = float(ks[int(np.argmin(pay))])

        if abs(balance) < 0.10:
            regime = "MIXED"
        else:
            regime = "DAMPEN" if balance > 0 else "AMPLIFY"
        return {"ok": True, "regime": regime, "balance": round(balance, 3), "flip": flip,
                "call_wall": call_wall, "put_wall": put_wall, "max_pain": pain,
                "F": float(F), "T_days": round(T * 365, 2), "expiry": expiry_iso,
                "strikes": [[float(k), round(float(a / gross), 4) if gross else 0.0] for k, a in zip(ks, net_k)]}

    def needs(self, chain_version, F):
        """True when update() with these inputs would recompute the map (T02: lets the caller skip
        building the per-strike IV dict otherwise)."""
        return (chain_version, round(F / 10.0) if F and np.isfinite(F) else None) != self.key

    # ── cadence: recompute when the chain changes or the forward has moved 10 pts ──
    def update(self, chain_version, oi, expiry_iso, now_dt, F, iv_by_strike, atm_iv):
        try:
            self.now_s = now_dt.timestamp()
        except Exception:
            self.now_s = None
        if chain_version != self._chain_v:
            # C-50 / WP-7: the map's age is the age of its CHAIN, so a recompute because the
            # forward moved 10 pts on the same chain does not make it fresh again
            self._chain_v = chain_version
            self.built_s = self.now_s
        k = (chain_version, round(F / 10.0) if F and np.isfinite(F) else None)
        if k != self.key:
            self.key = k
            try:
                self.v = self.compute(oi, expiry_iso, now_dt, F, iv_by_strike, atm_iv)
            except Exception as e:                       # an observer: a bad chain must not stop the loop
                self.v = {"ok": False, "why": f"gex error: {e}"}
        return self.v

    def age_s(self):
        if self.built_s is None or self.now_s is None:
            return None
        return self.now_s - self.built_s

    def stale(self):
        """Older than STALE_X x CHAIN_POLL_S. update() always stamps the build time; a map
        set without it (no clock known) is not judged."""
        a = self.age_s()
        return a is not None and a > STALE_X * config.CHAIN_POLL_S

    # ── the advisor: does the gamma regime argue against buying this direction now? ──
    def advise(self, d, fut):
        """fut = live Nifty FUTURES (the strikes and the map are in forward space, not cash spot)."""
        v = self.v
        if not v.get("ok") or not fut:
            return False, "no gamma map yet"
        if self.stale():
            return False, "gamma map stale"
        if v["regime"] == "DAMPEN":
            # hedging leans against the move. The one escape: the flip lies AHEAD in the trade
            # direction and close enough (< 30 pts) that the move would cross into the amplifying
            # zone - then hedging turns from brake to accelerator once it is crossed.
            fl = v.get("flip")
            ahead = fl is not None and 0 < (fl - fut) * d < 30
            if not ahead:
                return True, f"gamma DAMPENS moves (balance {v['balance']:+.2f}): spikes tend to fade"
        wall = v.get("call_wall") if d > 0 else v.get("put_wall")
        if wall is not None and 0 < (wall - fut) * d < 20:
            return True, f"{'call' if d > 0 else 'put'} gamma wall {wall:.0f} is only {abs(wall - fut):.0f} pts ahead"
        why = f"gamma {v['regime'].lower()} (balance {v['balance']:+.2f})"
        if v.get("flip"):
            why += f", flip {v['flip']:.0f}"
        return False, why
