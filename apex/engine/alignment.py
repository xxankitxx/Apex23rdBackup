"""A read-only comparison of current conductor source positions for the LIVE panel."""

from datetime import date
from math import isfinite
from numbers import Real

from . import conductor, summit


def _number(x):
    try:
        return float(x) if isinstance(x, Real) and not isinstance(x, bool) and isfinite(x) else None
    except OverflowError:
        return None


def _current(p):
    # A stale price alone does not change an independently current position.
    if p.get("unresolved") or p.get("stale") or p.get("adjustment"):
        return False
    if "qty" in p:
        qty = _number(p["qty"])
        if not qty or qty < 0 or not qty.is_integer():
            return False
    if "t_in" in p or p.get("trigger_t") is not None:
        opened = _number(p.get("t_in"))
        trigger = opened if p.get("trigger_t") is None else _number(p["trigger_t"])
        if not trigger or not opened or not 0 < trigger <= opened:
            return False
    return True


def _dated(expiry, day):
    try:
        return date.fromisoformat(expiry).isoformat() == expiry and expiry >= str(day)
    except (TypeError, ValueError):
        return False


def _peer(name, instance, book, day, side):
    row = dict(book=name, instance=instance, state="unavailable", rr=None, strike=None, pending=False)
    if (book is None or getattr(book, "day", None) != day or not hasattr(book, "pos")
            or getattr(book, "name", instance) != instance):
        return row
    p = book.pos
    if p is None:
        # An unfilled entry is still flat. Do not use the last trade or signal as a vote.
        ctl = getattr(book, "ctl", {})
        if isinstance(ctl, dict):
            row.update(state="neutral", pending=bool(ctl.get("pending_entry")))
    elif isinstance(p, dict) and _current(p) and p.get("rr") in ("CE", "PE"):
        k = _number(p.get("strike"))
        if "strike" in p and (not k or k < 0 or not k.is_integer()):
            return row
        if p.get("key") is not None:
            bits = str(p["key"]).split("|")
            if (not k or len(bits) != 5 or bits[:2] != ["NIFTY", "OPT"] or not _dated(bits[2], day)
                    or bits[-1] != p["rr"] or bits[3] != str(int(k))
                    or (p.get("expiry") and str(p["expiry"]) != bits[2])):
                return row
        row.update(state="for" if p["rr"] == side else "against", rr=p["rr"],
                   strike=k if k and k > 0 else None)
    return row


def view(c, books, day, with_roster=False):
    """Use the account fill as the reference even when its source has since exited.

    account_books describes the V4/Summit roster. Earlier regimes had different
    pools on expiry days, so do not project today's comparison onto those sessions.
    """
    cb = books.get(conductor.BOOK)
    p = getattr(cb, "pos", None)
    if (not isinstance(p, dict) or not _current(p) or getattr(cb, "day", None) != day
            or getattr(cb, "name", conductor.BOOK) != conductor.BOOK
            or str(day) < conductor.REGIME_V4_FROM):
        return None
    src, side, key, t_in = p.get("src"), p.get("rr"), p.get("key"), _number(p.get("t_in"))
    eligible = conductor.account_books(day)
    if src not in eligible or side not in ("CE", "PE") or not isinstance(key, str) or not key or t_in is None:
        return None

    # ManagedSummit.step can substitute edge_clock under the logical apex_edge name.
    clock = "clock" in getattr(c, "features", ())

    def resolve(name):
        return "edge_clock" if clock and name == summit.PULL else name

    source = p.get("source_instance", resolve(src))
    if not isinstance(source, str) or source != resolve(src):
        return None
    parts = key.split("|")
    if (len(parts) != 5 or parts[:2] != ["NIFTY", "OPT"] or parts[4] != side
            or not _dated(parts[2], day) or not (1 <= len(parts[3]) <= 6 and parts[3].isascii()
                                                  and parts[3].isdigit() and parts[3][0] != "0")
            or not 0 < int(parts[3]) < 500000
            or (p.get("expiry") and str(p["expiry"]) != parts[2])
            or ("strike" in p and _number(p["strike"]) != int(parts[3]))
            or not any(m.get("book") == src for m in c.members)):
        return None
    roster = []
    seen = {src, source}
    held = books.get(source)
    identities = {id(held)} if held is not None else set()
    for m in c.members:
        name = m.get("book")
        if name not in eligible or name in seen:
            continue
        instance = resolve(name)
        if instance in seen:
            continue
        seen.update((name, instance))
        book = books.get(instance)
        # Two names can refer to one underlying book. Missing books must each
        # remain visible, so never deduplicate on the identity of None.
        if book is not None:
            if id(book) in identities:
                continue
            # A misplaced alias preceding its real owner should not consume
            # the identity and suppress the later, correctly named vote.
            if getattr(book, "name", instance) == instance:
                identities.add(id(book))
        roster.append((name, instance, book))
    out = dict(src=src, rr=side, key=key, t_in=t_in, source_instance=source, rows=[])
    if with_roster:
        out["expected"] = [name for name, _, _ in roster]
        if p.get("trigger_t") is not None:
            out["trigger_t"] = p["trigger_t"]
    for name, instance, book in roster:
        try:
            row = _peer(name, instance, book, day, side)
        except (KeyError, ValueError, TypeError, OverflowError, AttributeError):
            row = _peer(name, instance, None, day, side)
        out["rows"].append(row)
    return out
