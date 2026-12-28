# 13 Dec: the flow desk of the live trade panel, copied unchanged from research/oiregime13dec/flow/card.py (report 131,
# section 15). Display only. The counted record beside each reading is in records.json, recounted by the lead.
"""13 Dec: the money-flow desk's block of the live trade panel (brief: research/oiregime13dec/CARD.md).

Where new option money is going, seen from the trade's own option. Four readings, each from the live money map
view only (apex/engine/moneymap.py): no file reads, no look-ahead, never raises.

A PICTURE WITH A COUNTED RECORD, NOT A REASON TO TAKE OR REFUSE A TRADE (docs/131: this money follows the index).
Every cut point below was chosen on the discovery days (to 20 Nov 2026) only, as rounded thirds of the 156
discovery trades, and then counted once on the held-back days by card_count.py.
"""
DESK = "flow"
TITLE = "Where new money went"

# ---- cut points, fixed on discovery days only ----
MIN_TODAY = 15            # minutes of session before "change today" means anything
MIN_HALF_HOUR = 30        # minutes of session before a 30-minute change is a full 30 minutes
TILT_LO, TILT_HI = -0.35, -0.15     # (own - other) / (|own| + |other|) of today's new contracts at the three strikes
D30_LO, D30_HI = -8.0, 5.0          # own side's 30-min % change minus the other side's, percentage points
CROWD_LO, CROWD_HI = 6.0, 9.5       # own option's open contracts as % of its side's contracts within 400 points
ITM_LO, ITM_HI = 0.45, 0.80         # own side's share of all in-the-money rupees

LAKH, CR = 1e5, 1e7


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if x == x and abs(x) != float("inf") else None


def _names(trade):
    side = str((trade or {}).get("side") or "").upper()
    if side == "CE":
        return "c", "p", "call", "put"
    if side == "PE":
        return "p", "c", "put", "call"
    return None, None, None, None


def _minute(view):
    m = _num((view or {}).get("m"))
    return int(m) if m is not None else None


def _three(view, strike):
    """the rows of the trade's strike and of the strike on each side of it; [] when the strike is not on the map."""
    try:
        rows = [r for r in (view.get("rows") or []) if isinstance(r, dict) and _num(r.get("k")) is not None]
        rows.sort(key=lambda r: float(r["k"]))
        k = _num(strike)
        j = next((i for i, r in enumerate(rows) if k is not None and abs(float(r["k"]) - k) < 0.5), None)
        if j is None:
            return [], None
        return rows[max(j - 1, 0):j + 2], rows[j]
    except Exception:
        return [], None


def _sum(rows, key, field):
    tot, got = 0.0, False
    for r in rows:
        x = _num((r.get(key) or {}).get(field))
        if x is not None:
            tot, got = tot + x, True
    return tot if got else None


def _rupees(rows, key):
    """crore of premium on today's change at these strikes (change x price now); None when no price."""
    tot, got = 0.0, False
    for r in rows:
        c = r.get(key) or {}
        d, px = _num(c.get("d_oi")), _num(c.get("px"))
        if d is not None and px is not None:
            tot, got = tot + d * px / CR, True
    return tot if got else None


def _lakh(x):
    return f"{x / LAKH:+,.1f} lakh"


def _blank(rid, title, says, value="no reading yet"):
    return {"id": rid, "title": title, "bin": None, "value": value, "says": says}


def _new_at_strike(view, trade):
    rid, title = "new_at_strike", "New contracts at your strikes"
    own, opp, o_name, x_name = _names(trade)
    if own is None:
        return _blank(rid, title, "The trade's side is not known, so this cannot be read.")
    three, _ = _three(view, (trade or {}).get("strike"))
    if not three:
        return _blank(rid, title, "Your strike is not on the money map right now.")
    a, b = _sum(three, own, "d_oi"), _sum(three, opp, "d_oi")
    if a is None or b is None:
        return _blank(rid, title, "Today's change in open contracts at your strikes is not known yet.")
    lo, hi = int(float(three[0]["k"])), int(float(three[-1]["k"]))
    ra, rb = _rupees(three, own), _rupees(three, opp)
    val = f"{o_name}s {_lakh(a)}, {x_name}s {_lakh(b)} today at {lo}-{hi}"
    if ra is not None and rb is not None:
        val += f" (₹{ra:+,.0f} cr against ₹{rb:+,.0f} cr of premium)"
    m = _minute(view)
    den = abs(a) + abs(b)
    if m is None or m < MIN_TODAY or den <= 0:
        return _blank(rid, title, "The session is too young for today's change in open contracts to mean much.", val)
    tilt = (a - b) / den
    if tilt <= TILT_LO:
        bn = "other_side"
        says = (f"At your strike and the one each side of it, far more new {x_name} contracts than {o_name} contracts "
                f"have been opened today: the new money here is on the other side from your {o_name}.")
    elif tilt <= TILT_HI:
        bn = "leaning_other"
        says = (f"At your strikes somewhat more new {x_name} contracts than {o_name} contracts have been opened today, "
                f"which is the ordinary picture for an option bought a little in the money.")
    else:
        bn = "own_side"
        says = (f"At your strikes about as many new {o_name} contracts as {x_name} contracts, or more, have been opened "
                f"today: new money has come into your own option's side.")
    return {"id": rid, "title": title, "bin": bn, "value": val, "says": says}


def _half_hour(view, trade):
    rid, title = "half_hour", "Last half hour, both sides"
    own, opp, o_name, x_name = _names(trade)
    if own is None:
        return _blank(rid, title, "The trade's side is not known, so this cannot be read.")
    a = _num(((view or {}).get(o_name) or {}).get("near_oi_chg30"))
    b = _num(((view or {}).get(x_name) or {}).get("near_oi_chg30"))
    if a is None or b is None:
        return _blank(rid, title, "There is no 30-minute change in open contracts yet.")
    val = f"open {o_name}s {a:+.1f} %, open {x_name}s {b:+.1f} % in 30 min, within 400 points of the index"
    m = _minute(view)
    if m is None or m < MIN_HALF_HOUR:
        return _blank(rid, title, "The session is under half an hour old, so there is no full 30-minute change yet.", val)
    d = a - b
    way = "risen" if own == "c" else "fallen"
    back = "fallen" if own == "c" else "risen"
    f30 = _num((view or {}).get("f30"))
    moved = f" Over this half hour the index moved {f30:+.0f} points." if f30 is not None else ""
    if d <= D30_LO:
        bn = "other_faster"
        says = (f"In the last half hour open {x_name} contracts near the index grew clearly faster than open {o_name} "
                f"contracts. That is what the book usually looks like after the index has already {way}: "
                f"the money is rebuilt behind a move, it does not come before it.{moved}")
    elif d <= D30_HI:
        bn = "level"
        says = (f"In the last half hour open {o_name} and {x_name} contracts near the index changed by about the same "
                f"amount: the money has not leaned either way.{moved}")
    else:
        bn = "own_faster"
        says = (f"In the last half hour open {o_name} contracts near the index grew clearly faster than open {x_name} "
                f"contracts. That is what the book usually looks like after the index has {back}, "
                f"so the money has not yet turned round to your {o_name}'s side.{moved}")
    return {"id": rid, "title": title, "bin": bn, "value": val, "says": says}


def _crowd(view, trade):
    rid, title = "crowd", "Is your option crowded"
    own, opp, o_name, x_name = _names(trade)
    if own is None:
        return _blank(rid, title, "The trade's side is not known, so this cannot be read.")
    _, row = _three(view, (trade or {}).get("strike"))
    oi = _num(((row or {}).get(own) or {}).get("oi"))
    near = _num(((view or {}).get(o_name) or {}).get("near_oi"))
    if oi is None or near is None or near <= 0:
        return _blank(rid, title, "Open contracts at your strike are not on the money map right now.")
    sh = 100.0 * oi / near
    val = f"{sh:.1f} % of all open {o_name}s within 400 points of the index ({oi / LAKH:,.1f} lakh)"
    if sh <= CROWD_LO:
        bn = "thin"
        says = (f"Your {o_name} is a thinly held strike: it carries a small part of the open {o_name} contracts near "
                f"the index, so few people's money is sitting in it.")
    elif sh <= CROWD_HI:
        bn = "ordinary"
        says = f"Your {o_name} carries an ordinary share of the open {o_name} contracts near the index."
    else:
        bn = "crowded"
        says = (f"Your {o_name} is one of the crowded strikes: about one in every {max(round(100.0 / sh), 1)} open "
                f"{o_name} contracts near the index sits in it.")
    return {"id": rid, "title": title, "bin": bn, "value": val, "says": says}


def _in_money(view, trade):
    rid, title = "in_money", "Rupees already in the money"
    own, opp, o_name, x_name = _names(trade)
    if own is None:
        return _blank(rid, title, "The trade's side is not known, so this cannot be read.")
    a = _num(((view or {}).get(o_name) or {}).get("itm_cr"))
    b = _num(((view or {}).get(x_name) or {}).get("itm_cr"))
    if a is None or b is None or a < 0 or b < 0 or a + b <= 0:
        return _blank(rid, title, "The in-the-money rupees of the two sides are not known right now.")
    sh = a / (a + b)
    val = f"{o_name}s ₹{a:,.0f} cr, {x_name}s ₹{b:,.0f} cr in the money ({100 * sh:.0f} % on your side)"
    way = "up" if own == "c" else "down"
    if sh <= ITM_LO:
        bn = "other_side"
        says = (f"Most of the rupees already in the money belong to the {x_name}s, not to your side: measured against "
                f"where the open positions sit, the index has so far gone the other way from your {o_name}.")
    elif sh <= ITM_HI:
        bn = "shared"
        says = (f"The rupees already in the money are shared between calls and puts: the index is sitting in the "
                f"middle of the open positions, not far out on either side.")
    else:
        bn = "own_side"
        says = (f"Nearly all the rupees already in the money are on your {o_name}'s side: measured against where the "
                f"open positions sit, the index has already come a long way {way} before this trade.")
    return {"id": rid, "title": title, "bin": bn, "value": val, "says": says}


def readings(view, prev, trade):
    """view: money map view dict; prev: {5:..,15:..,30:..} or {}; trade: {"side","strike","entry","book"}.
    Returns the four readings in display order. `prev` is not needed by this desk: the 30-minute change it uses is
    already in the view (`near_oi_chg30`)."""
    out = []
    for f in (_new_at_strike, _half_hour, _crowd, _in_money):
        try:
            v = view if isinstance(view, dict) and view.get("ok", True) else {}
            out.append(f(v, trade if isinstance(trade, dict) else {}))
        except Exception:
            out.append(_blank(f.__name__.lstrip("_"), "reading not available", "This could not be read right now."))
    return out
