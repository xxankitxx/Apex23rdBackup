"""Corrected ORB rows for the Doc 244 studies, with explicit missing coverage."""
from datetime import datetime, timedelta
from math import isfinite

from apex.engine import rules

BASE = "spot_orb45"
RESTRICTED = {BASE + "_r002": rules.r002, BASE + "_r003": rules.r003, BASE + "_r005": rules.r005}


def _photo(originals, row, entry):
    # mkorb.py uses b1.rebuild(lag=1). The trigger is the *completed* second
    # immediately before the corrected buy. Never use a fill from the next
    # second, an earlier break or exit-dependent fields such as realized P&L.
    matches = [
        t for t in originals
        if t.get("rr") == row["rr"] and t.get("strike") == row["strike"]
        and (not row.get("expiry") or t.get("expiry") == row["expiry"])
        and t.get("trigger_t") is not None and t.get("t_in") is not None
        and entry - 1 <= t["trigger_t"] <= t["t_in"] < entry
    ]
    if len(matches) != 1:
        return None
    # Legacy corrected rows omit expiry. Only carry the underlying and market
    # fields used by these studies, never a contract quote from the old fill.
    weather = matches[0].get("weather_trig") or {}
    return {k: weather[k] for k in ("expiry_day", "mins_open", "er60", "dir60",
            "breadth_dir", "regime", "vix", "range_vs_norm", "rv15_spot", "day_move")
            if k in weather}


def _known(rule, weather):
    if rule is rules.r005:
        return True
    if not weather:
        return False
    if rule is rules.r003:
        b = weather.get("breadth_dir")
        return b is not None and isfinite(b) and 0 <= b <= 1
    if weather.get("expiry_day") is True:
        return True
    m = weather.get("mins_open")
    if weather.get("expiry_day") is not False or m is None or not isfinite(m):
        return False
    return m < 60 or all(weather.get(k) is not None and isfinite(weather[k]) for k in ("er60", "dir60"))


def correct_opening(day, recorded, corrected, cost):
    """Return day rows. A missing key means unknown, an empty list means inactive.

    Restricted rows are subsets of the corrected base opportunities. They are
    not independent reconstructions of a variant's flat or occupied state.
    """
    if day > "2026-12-24":
        return recorded
    out = recorded.copy()
    for book in (BASE, *RESTRICTED):
        if book in out:
            out[book] = []
    start = datetime.fromisoformat(day + "T09:00:00+05:30")
    for t in corrected:
        if t["day"] != day:
            continue
        trigger = start + timedelta(seconds=t["a"] - 1)
        entry, exit_time = start.timestamp() + t["a"], start.timestamp() + t["z"]
        if not (0 < t["a"] < t["z"] < 15 * 3600 and isfinite(t["cost"])):
            raise ValueError(f"Invalid corrected opening range record on {day}")
        w = _photo(recorded.get(BASE) or (), t, entry)
        row = dict(rr=t["rr"], strike=t["strike"], t_in=entry, t_out=exit_time,
                   ret_pct=t["cost"] + cost, reason=t["reason"], weather_trig=w)
        if BASE in out:
            out[BASE].append(row)
        for book, rule in RESTRICTED.items():
            if book not in out:
                continue
            if not _known(rule, w):
                # One unknown decision makes a complete day comparison impossible.
                del out[book]
            elif rule(w or {}, {"now_dt": trigger}, "ORB") is None:
                out[book].append(row.copy())
    return out
