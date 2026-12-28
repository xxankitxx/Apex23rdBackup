"""Frozen Doc 209 nominations and independent entry checks from Doc 205."""

from math import inf
from types import MappingProxyType


# The "selected" column for the 24 "repeated improvement" rows, in Doc 209 order.
# Keep this fixed. Running a check must never read outcomes or select a new rule.
PROFILES = MappingProxyType({
    "conductor_alt": "failed_thrust",
    "conductor_f2": "failed_thrust",
    "conductor_f6": "failed_thrust",
    "conductor_f8": "failed_thrust",
    "conductor_fd": "failed_thrust",
    "conductor_fo": "unconfirmed_recovery",
    "conductor_four": "trend_conflict",
    "conductor_g3": "failed_thrust",
    "conductor_m": "failed_thrust",
    "conductor_p4": "failed_thrust",
    "conductor_rg": "trend_conflict",
    "conductor_rt": "failed_thrust",
    "conductor_sl": "trend_conflict",
    "conductor_ts": "failed_thrust",
    "conductor_wp60": "failed_thrust",
    "conductor_xs": "failed_thrust",
    "fade60": "unconfirmed_recovery",
    "n01_absorb": "failed_thrust",
    "n01_ctl_flow": "trend_conflict",
    "n06_ctl_breadth": "unconfirmed_recovery",
    "p02_clock": "unconfirmed_recovery",
    "p05_adaptive": "unconfirmed_recovery",
    "spot_dc12_t12_1130": "unconfirmed_recovery",
    "spot_dc12_t12_first": "failed_thrust",
})

_TREND = ("DIRECTIONAL", "BREAKOUT")
_REGIMES = _TREND + ("COMPRESSION", "EXHAUSTION", "RANGE", "UNCERTAIN", "WARMING")


def _price(value) -> bool:
    return type(value) in (int, float) and 0 < value < inf


def _quote(pair) -> bool:
    return (isinstance(pair, tuple) and len(pair) == 2
            and _price(pair[0]) and _price(pair[1]) and pair[0] <= pair[1])


def decide(rule: str, side: int, futures: tuple | None = None, quotes: tuple | None = None,
           regime: str | None = None, regime_dir: int | None = None) -> str:
    """Evaluate a single rule at the trigger for a call (+1) or put (-1).

    Supply futures prices and (bid, ask) pairs at -60, -30 and 0 seconds.
    The caller must replace stale or unavailable observations with None.
    Only 'veto' blocks entry. 'unknown' preserves the source decision.
    """
    if rule not in ("failed_thrust", "unconfirmed_recovery", "trend_conflict"):
        raise ValueError(f"Unknown Doc 209 rule {rule!r}")
    if type(side) is not int or side not in (-1, 1):
        return "unknown"

    if rule == "trend_conflict":
        if (not isinstance(regime, str) or regime not in _REGIMES
                or type(regime_dir) not in (int, float) or regime_dir not in (-1, 0, 1)):
            return "unknown"
        return "veto" if regime in _TREND and regime_dir == -side else "allow"

    if not isinstance(futures, tuple) or len(futures) != 3 or not all(map(_price, futures)):
        return "unknown"
    # In these coordinates, a rise always favors the option buyer.
    first, prior, now = (side * price for price in futures)
    if rule == "failed_thrust":
        return "veto" if prior > first and now <= first else "allow"

    if not isinstance(quotes, tuple) or len(quotes) != 3 or not all(map(_quote, quotes)):
        return "unknown"
    (first_bid, _), (prior_bid, prior_ask), (bid, _) = quotes
    weak = prior < first and prior_bid < first_bid
    recovered = now > prior and bid >= prior_ask
    return "veto" if weak and not recovered else "allow"
