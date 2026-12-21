"""A read-only comparison of current conductor source positions for the LIVE panel."""

from math import isfinite
from numbers import Real

from . import conductor, summit


def _number(x):
    return float(x) if isinstance(x, Real) and not isinstance(x, bool) and isfinite(x) else None


def _peer(name, instance, book, day, side):
    row = dict(book=name, instance=instance, state="unavailable", rr=None, strike=None, pending=False)
    if book is None or getattr(book, "day", day) != day or not hasattr(book, "pos"):
        return row
    p = book.pos
    if p is None:
        # An unfilled entry is still flat. Do not use the last trade or signal as a vote.
        ctl = getattr(book, "ctl", {})
        if isinstance(ctl, dict):
            row.update(state="neutral", pending=bool(ctl.get("pending_entry")))
    elif isinstance(p, dict) and not p.get("unresolved") and p.get("rr") in ("CE", "PE"):
        k = _number(p.get("strike"))
        row.update(state="for" if p["rr"] == side else "against", rr=p["rr"],
                   strike=k if k and k > 0 else None)
    return row


def view(c, books, day):
    """Use the account fill as the reference even when its source has since exited.

    account_books describes the V4/Summit roster. Earlier regimes had different
    pools on expiry days, so do not project today's comparison onto those sessions.
    """
    cb = books.get(conductor.BOOK)
    p = getattr(cb, "pos", None)
    if (not isinstance(p, dict) or p.get("unresolved") or getattr(cb, "day", day) != day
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

    source = p.get("source_instance") or resolve(src)
    if not isinstance(source, str):
        return None
    rows = []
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
            identities.add(id(book))
        rows.append(_peer(name, instance, book, day, side))
    return dict(src=src, rr=side, key=key, t_in=t_in, source_instance=source, rows=rows)
