# 13 Dec: the dealer desk of the live trade panel, copied unchanged from research/oiregime13dec/dealer/card.py (report 131,
# section 15). Display only. The counted record beside each reading is in records.json, recounted by the lead.
"""Dealer / settlement desk: its block of the live trade panel (13 Dec 2026, brief research/oiregime13dec/CARD.md).

A PICTURE, NOT A RULE. Report 131: the index did not drift to the settle level, the big strikes did not hold it
better than round numbers, and no entry rule built from these levels removed losers without removing winners.
This block says where the option money would be paid least, what the trade's direction costs the option writers,
which big strike stands in the way, and whether those levels moved in the last half hour. The counted record of
past trades in the same state is in card.json (made by card_count.py).

Every cut point below was chosen on the DISCOVERY trades only (day <= 2026-11-20) and then frozen.
Pure Python, no file reads, never raises: a reading that cannot be made comes back with bin None.
"""

DESK = "dealer"
TITLE = "Where option money settles"

# ---- cut points, fixed on discovery days only ----
PAIN_AT = 25.0          # index within this many points of the settle level counts as "at it"
PAIN_FAR = 75.0         # more than this many points past it, in the trade's direction, counts as "far past"
SLOPE_MID = 150.0       # crore per 100 points
SLOPE_BIG = 300.0
WALL_NEAR = 50.0        # points to the big strike ahead
WALL_MID = 200.0
STALE_S = 180.0         # open-interest picture older than this many seconds is called old in the sentence

BINS = {
    "settle_level": [("toward", "trade heads back toward the settle level (index 25+ points short of it)"),
                     ("at", "index within 25 points of the settle level"),
                     ("past", "index already 25 to 75 points past it, trade goes further"),
                     ("far_past", "index more than 75 points past it, trade goes further")],
    "cost_100": [("saves", "100 points the trade's way saves the writers money"),
                 ("costs_small", "costs the writers up to 150 crore"),
                 ("costs_mid", "costs the writers 150 to 300 crore"),
                 ("costs_big", "costs the writers more than 300 crore")],
    "wall_ahead": [("near", "big strike ahead within 50 points"),
                   ("mid", "big strike ahead 50 to 200 points away"),
                   ("clear", "big strike ahead more than 200 points away")],
    "levels_30m": [("steady", "settle level and the big strike ahead both unchanged in 30 minutes"),
                   ("with", "one or both moved the trade's way, none against"),
                   ("against", "one or both moved against the trade")],
}
TITLES = {"settle_level": "Index against the settle level",
          "cost_100": "What 100 points costs writers",
          "wall_ahead": "Big strike in the way",
          "levels_30m": "Levels moved, last 30 minutes"}
HOW = {
    "settle_level": "The settle level (max pain) is the index level at which all open options together would be paid "
                    "the least at expiry; we measure how many points the index is short of it or past it in the "
                    "direction of the trade.",
    "cost_100": "The extra crore of rupees the option writers as a body would have to pay out if the index settled "
                "100 points further in the trade's direction (minus means they would pay out less).",
    "wall_ahead": "Points from the index to the strike with the most open contracts in the trade's path: the biggest "
                  "call strike above for a call, the biggest put strike below for a put.",
    "levels_30m": "Whether the settle level and the big strike ahead are the same as 30 minutes ago, or have shifted "
                  "the trade's way or against it; needs 30 minutes of session.",
}


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if x == x and abs(x) != float("inf") else None


def _get(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _sign(trade):
    s = (trade or {}).get("side") if isinstance(trade, dict) else None
    return 1 if s == "CE" else -1 if s == "PE" else None


def _lvl(x):
    return f"{int(round(x)):,}"


def _pts(x):
    return f"{abs(x):.0f}"


def _old(view):
    a = _num(_get(view, "chain_age"))
    return " (The open-interest picture is over 3 minutes old.)" if a is not None and a > STALE_S else ""


def _none(rid, why):
    return {"id": rid, "title": TITLES[rid], "bin": None, "value": "no reading yet", "says": why}


def _settle(view, s):
    rid = "settle_level"
    F, mp = _num(_get(view, "F")), _num(_get(view, "maxpain"))
    if s is None or F is None or mp is None:
        return _none(rid, "The settle level cannot be read yet.")
    gap = F - mp
    sg = s * gap                                   # + = the index is already past the level, the trade's way
    way = "up" if s > 0 else "down"
    where = "above" if gap > 0 else "below"
    value = f"settle level {_lvl(mp)}, index {_pts(gap)} points {where}"
    if sg <= -PAIN_AT:
        b = "toward"
        says = (f"Option holders would be paid least at {_lvl(mp)}; the index is {_pts(gap)} points {where} it, so "
                f"this trade is a move {way} toward that level.")
    elif sg <= PAIN_AT:
        b = "at"
        says = (f"The index is sitting on the level where option holders would be paid least ({_lvl(mp)}); "
                f"this trade needs it to leave that level going {way}.")
    elif sg <= PAIN_FAR:
        b = "past"
        says = (f"The index is already {_pts(gap)} points {where} the level where option holders would be paid least "
                f"({_lvl(mp)}); this trade needs it to go further {way}, away from that level.")
    else:
        b = "far_past"
        says = (f"The index is already far ({_pts(gap)} points) {where} the level where option holders would be paid "
                f"least ({_lvl(mp)}); this trade needs it to stretch further {way}.")
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says + _old(view)}


def _cost(view, s):
    rid = "cost_100"
    sl = _num(_get(view, "slope_cr_100"))
    if s is None or sl is None:
        return _none(rid, "The cost to the writers cannot be read yet.")
    c = s * sl                                     # crore the writers pay out more if the index settles 100 points the trade's way
    way = "up" if s > 0 else "down"
    amt = f"₹{abs(c):,.0f} cr"
    if c <= 0:
        b = "saves"
        value = f"{amt} saved by the writers per 100 points {way}"
        says = (f"If the index settled 100 points further {way}, option writers as a body would pay out about {amt} "
                f"less: the trade's direction is the cheaper one for them.")
    else:
        b = "costs_small" if c <= SLOPE_MID else "costs_mid" if c <= SLOPE_BIG else "costs_big"
        size = {"costs_small": "a small bill", "costs_mid": "a middling bill", "costs_big": "a large bill"}[b]
        value = f"{amt} more paid by the writers per 100 points {way}"
        says = (f"If the index settled 100 points further {way}, option writers as a body would pay out about {amt} "
                f"more, {size} by the measure of past trades; in the past they did not stop such moves.")
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says + _old(view)}


def _walls(view, s):
    """(ahead, behind) wall dicts for the trade's direction, each may be None."""
    cw, pw = _get(view, "cwall"), _get(view, "pwall")
    cw = cw if isinstance(cw, dict) else None
    pw = pw if isinstance(pw, dict) else None
    return (cw, pw) if s > 0 else (pw, cw)


def _wall(view, s):
    rid = "wall_ahead"
    if s is None or not isinstance(view, dict):
        return _none(rid, "The big strikes cannot be read yet.")
    ahead, behind = _walls(view, s)
    k, d = _num(_get(ahead, "k")), _num(_get(ahead, "dist"))
    if k is None or d is None:
        return _none(rid, "No big strike can be read in the trade's path yet.")
    kind, pos = ("call", "above") if s > 0 else ("put", "below")
    okind, opos = ("put", "below") if s > 0 else ("call", "above")
    d = max(d, 0.0)
    value = f"biggest {kind} strike {_lvl(k)}, {_pts(d)} points {pos}"
    kb, db = _num(_get(behind, "k")), _num(_get(behind, "dist"))
    back = f" Behind the trade, the biggest {okind} strike is {_lvl(kb)}, {_pts(db)} points {opos}." \
        if kb is not None and db is not None else ""
    if kb is not None and db is not None:
        value += f"; biggest {okind} strike {_lvl(kb)}, {_pts(db)} {opos}"
    if d <= WALL_NEAR:
        b = "near"
        says = (f"The strike with the most open {kind} contracts, {_lvl(k)}, is only {_pts(d)} points {pos}: the trade "
                f"runs straight into it. In the past such strikes did not hold the index better than any round number.")
    elif d <= WALL_MID:
        b = "mid"
        says = (f"The strike with the most open {kind} contracts, {_lvl(k)}, is {_pts(d)} points {pos}: the trade has "
                f"some room before it meets it.")
    else:
        b = "clear"
        says = (f"The strike with the most open {kind} contracts, {_lvl(k)}, is {_pts(d)} points {pos}: nothing big "
                f"stands in the trade's path for now.")
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says + back + _old(view)}


def _moved(view, prev, s):
    rid = "levels_30m"
    p = prev.get(30) if isinstance(prev, dict) else None
    if s is None or not isinstance(p, dict):
        return _none(rid, "The session is not 30 minutes old in this picture, so nothing can be compared yet.")
    mp, mp0 = _num(_get(view, "maxpain")), _num(p.get("mp"))
    ahead, _ = _walls(view, s)
    k, k0 = _num(_get(ahead, "k")), _num(p.get("cw" if s > 0 else "pw"))
    if mp is None or mp0 is None:
        return _none(rid, "The settle level of 30 minutes ago is missing, so nothing can be compared yet.")
    dm = s * (mp - mp0)                            # + = the settle level moved the trade's way
    dw = s * (k - k0) if k is not None and k0 is not None else 0.0   # + = the big strike ahead stepped further away
    way = "up" if s > 0 else "down"
    parts, vals = [], []
    if dm:
        parts.append(f"the settle level moved {_pts(dm)} points {'up' if mp > mp0 else 'down'}, from {_lvl(mp0)} to "
                     f"{_lvl(mp)}, {'the same way as' if dm > 0 else 'against'} the trade")
        vals.append(f"settle level {_lvl(mp0)} to {_lvl(mp)}")
    else:
        vals.append(f"settle level unchanged at {_lvl(mp)}")
    if dw:
        parts.append(f"the big strike ahead changed from {_lvl(k0)} to {_lvl(k)}, "
                     f"{'further from' if dw > 0 else 'closer to'} the index")
        vals.append(f"big strike ahead {_lvl(k0)} to {_lvl(k)}")
    elif k is not None:
        vals.append(f"big strike ahead unchanged at {_lvl(k)}")
    if not dm and not dw:
        b = "steady"
        says = ("The settle level and the big strike ahead are where they were 30 minutes ago: the option money has "
                "not shifted its ground.")
    else:
        b = "against" if (dm < 0 or dw < 0) else "with"
        says = "In the last 30 minutes " + " and ".join(parts) + ". " + \
               ("These levels follow the index, so this mostly tells you the index has already moved " + way + "."
                if b == "with" else "That is a shift against this trade's direction; these levels follow the index, "
                                    "so it mostly records where the index has just been.")
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": "; ".join(vals), "says": says + _old(view)}


def readings(view, prev, trade):
    """view: money map view dict; prev: {5:..,15:..,30:..} or {}; trade: {"side","strike","entry","book"}.
    Returns a list of dicts, one per reading, in display order:
    {"id", "title", "bin" (None when it cannot be read), "value", "says"}."""
    s = _sign(trade)
    ok = isinstance(view, dict) and view.get("ok", True) is not False
    out = []
    for rid, fn in (("settle_level", lambda: _settle(view, s)), ("cost_100", lambda: _cost(view, s)),
                    ("wall_ahead", lambda: _wall(view, s)), ("levels_30m", lambda: _moved(view, prev, s))):
        try:
            out.append(fn() if ok else _none(rid, "The open-interest picture has not arrived yet."))
        except Exception:                          # a block on the screen must never stop the panel
            out.append(_none(rid, "This reading could not be made this minute."))
    return out
