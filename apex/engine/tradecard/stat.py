# 13 Dec: the stat desk of the live trade panel, copied unchanged from research/oiregime13dec/stat/card.py (report 131,
# section 15). Display only. The counted record beside each reading is in records.json, recounted by the lead.
"""Statistician's block of the live trade panel (13 Dec 2026): the BASE record.

The plainest facts about a trade at entry: which book gave it, where in the expiry week the day is, the time of day
and the price paid. None of them is a reason to take or refuse a trade (docs/130, docs/131); they are the yardstick
the other four desks' counted records are held against.

Pure Python. No file reads. Uses only `view` (apex/engine/moneymap.py Live.minute), `prev` and `trade`.
Every cut point below was chosen on the discovery days (to 20 Nov 2026) and then frozen.
"""
import datetime as _dt

from ... import book_names

DESK = "stat"
TITLE = "The base record"

BOOKS = {b: book_names.short(b) for b in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk")}      # the four counted books
ALIAS = {"c20_9y": "ts_c20_9y", "ec_noise_brk": "noise_brk"}

# frozen cut points (discovery days only)
CLOCK_EARLY = 30        # minutes after 09:15 of the last closed minute: below this = the first half hour
CLOCK_MID = 120         # below this = 09:45 to 11:15, from this on = after 11:15
PRICE_LOW = 120.0       # rupees paid for the option: up to this = cheap
PRICE_HIGH = 180.0      # above this = dear
CHAIN_OLD_S = 90.0      # the broker's whole-chain reading is polled about every 90 s; older than this is late
RUN_PCT = 10.0          # "ran" = closed at +10 % or more on the price paid (10 % is also what a full stop costs)

# wording bands for the in-trade chance (in 100) from apex/engine/winchance.chance
BANDS = [
    {"from": 0, "to": 20, "words": "trades in this spot mostly ended in a loss"},
    {"from": 20, "to": 40, "words": "more of them lost than won"},
    {"from": 40, "to": 60, "words": "about as many lost as won"},
    {"from": 60, "to": 80, "words": "more of them won than lost"},
    {"from": 80, "to": 101, "words": "most of them ended in profit"},
]


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if x == x and abs(x) != float("inf") else None


def _day(s):
    try:
        return _dt.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def book_key(book):
    b = ALIAS.get(book, book)
    return b if b in BOOKS else None


def chance_words(p, happened=None):
    """p = the in-trade chance in 100; happened = the counted figure of its proof band when there is one.
    Returns (words, n_in_10) or (None, None). The '6 in 10' is taken from what was counted, not from the formula."""
    p = _num(p)
    if p is None:
        return None, None
    p = min(max(p, 0.0), 100.0)
    h = _num(happened)
    k = min(max(int(round((h if h is not None else p) / 10.0)), 1), 9)      # never "0 in 10" or "10 in 10"
    for b in BANDS:
        if b["from"] <= p < b["to"]:
            return b["words"], k
    return None, None


def freshness(view):
    """one plain line on how far the open-interest picture can be trusted right now; never raises"""
    v = view if isinstance(view, dict) else {}
    if not v.get("ok", True) or not v:
        return "No open-interest reading yet."
    out = []
    age = _num(v.get("chain_age"))
    if age is None:
        out.append("The age of the broker's open-interest reading is not known.")
    elif age > CHAIN_OLD_S:
        out.append(f"The broker's open-interest reading is {age:.0f} seconds old, later than its usual 90: "
                   "the far strikes on every desk's picture may be out of date.")
    else:
        out.append(f"The broker's open-interest reading is {age:.0f} seconds old, which is normal.")
    d, f = _day(v.get("day")), _day(v.get("book_from"))
    if d and f:
        n = (d - f).days
        if n <= 0:
            out.append("The record of what writers were paid started today, so every 'writers' gain or loss' "
                       "figure covers today only.")
        else:
            out.append(f"The record of what writers were paid goes back {n} day{'s' if n != 1 else ''}.")
    return " ".join(out)


def _r_book(trade):
    b = book_key((trade or {}).get("book"))
    if b is None:
        return {"id": "book", "title": "Which book gave it", "bin": None, "value": "book not known",
                "says": "The book that gave this trade is not one of the four counted books, so there is no record for it."}
    nm = BOOKS[b]
    return {"id": "book", "title": "Which book gave it", "bin": b, "value": nm,
            "says": f"This trade comes from the {nm} book. Its own count of losers and winners is the yardstick "
                    "for every other line on this panel."}


def _r_week(view):
    v = view if isinstance(view, dict) else {}
    d, e, f = _day(v.get("day")), _day(v.get("expiry")), _day(v.get("book_from"))
    t = "Where in the expiry week"
    if d is None or e is None:
        return {"id": "week", "title": t, "bin": None, "value": "no reading yet",
                "says": "The day and the expiry date have not been read yet."}
    left = (e - d).days
    if left <= 0:
        return {"id": "week", "title": t, "bin": "expiry", "value": "expiry day",
                "says": "Today is expiry day: this option stops trading this afternoon, so its price moves fastest "
                        "and falls to nothing if the index does not go its way."}
    if f is not None and (d - f).days <= 0:
        return {"id": "week", "title": t, "bin": "first_day", "value": f"first day, {left} days to expiry",
                "says": f"This is the first day of this option's week ({left} days to expiry). The option is at its "
                        "dearest, and the record of what writers were paid covers today only."}
    return {"id": "week", "title": t, "bin": "mid_week", "value": f"{left} day{'s' if left != 1 else ''} to expiry",
            "says": f"A middle day of the week, {left} day{'s' if left != 1 else ''} before expiry."}


def _r_clock(view):
    v = view if isinstance(view, dict) else {}
    m = _num(v.get("m"))
    t = "Time of day"
    if m is None:
        return {"id": "clock", "title": t, "bin": None, "value": "no reading yet",
                "says": "The time of the last closed minute has not been read yet."}
    hh = 9 * 60 + 15 + int(m) + 1
    at = f"{hh // 60:02d}:{hh % 60:02d}"
    if m < CLOCK_EARLY:
        return {"id": "clock", "title": t, "bin": "first_half_hour", "value": f"{at}, first half hour",
                "says": "Entered in the first half hour. The other desks' open-interest pictures need 15 to 30 "
                        "minutes of session, so most of them cannot say anything yet."}
    if m < CLOCK_MID:
        return {"id": "clock", "title": t, "bin": "morning", "value": f"{at}, morning",
                "says": "Entered in the morning, between 09:45 and 11:15."}
    return {"id": "clock", "title": t, "bin": "after_1115", "value": f"{at}, after 11:15",
            "says": "Entered after 11:15, in the middle or late part of the session."}


def _r_price(trade):
    p = _num((trade or {}).get("entry"))
    t = "Price paid"
    if p is None or p <= 0:
        return {"id": "price", "title": t, "bin": None, "value": "price not known",
                "says": "The price paid for this option is not known yet."}
    val = f"₹{p:.1f} an option"
    if p <= PRICE_LOW:
        return {"id": "price", "title": t, "bin": "cheap", "value": val,
                "says": f"A cheap option (up to ₹{PRICE_LOW:.0f}). Cheap ones are mostly bought on or just before "
                        "expiry day; each rupee of movement is a bigger share of the price."}
    if p <= PRICE_HIGH:
        return {"id": "price", "title": t, "bin": "middle", "value": val,
                "says": f"A middle-priced option (₹{PRICE_LOW:.0f} to ₹{PRICE_HIGH:.0f})."}
    return {"id": "price", "title": t, "bin": "dear", "value": val,
            "says": f"A dear option (above ₹{PRICE_HIGH:.0f}). Dear ones are mostly bought early in the week, with the "
                    "most days left to expiry."}


def readings(view, prev, trade):
    """view: money map view dict; prev: {5:..,15:..,30:..} or {}; trade: {"side","strike","entry","book"}.
    Returns the four base readings in display order. Never raises."""
    out = []
    for fn, arg in ((_r_book, trade), (_r_week, view), (_r_clock, view), (_r_price, trade)):
        try:
            out.append(fn(arg))
        except Exception:                                  # a broken field must not take the panel down
            out.append({"id": fn.__name__[3:], "title": fn.__name__[3:], "bin": None, "value": "no reading",
                        "says": "This could not be read."})
    return out
