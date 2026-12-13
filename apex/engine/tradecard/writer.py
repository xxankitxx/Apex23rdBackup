# 13 Dec: the writer desk of the live trade panel, copied unchanged from research/oiregime13dec/writer/card.py (report 131,
# section 15). Display only. The counted record beside each reading is in records.json, recounted by the lead.
"""13 Dec: the OPTION-WRITERS desk's block of the live trade panel (brief: research/oiregime13dec/CARD.md).

The people who sold the option the trade buys: what they were paid on average, whether they are in profit or losing
now (at the trade's own strike, and each side as a whole), the level where they start to lose at settlement, and
whether positions on that side are being added or closed.

A PICTURE WITH A COUNTED RECORD, NOT A REASON TO TRADE. docs/131: this money follows the index and does not lead it.
Every cut point below was chosen on the discovery days only (to 20 Nov 2026) and is fixed here; card_count.py counts
the held-back days once. Pure Python + numpy, no file reads, never raises, uses only view, prev and trade.
"""
import numpy as np

DESK = "writer"
TITLE = "The sellers of your option"

# cut points, chosen on discovery days only (156 trades), do not tune
DEAR_DEEP = 25.0        # the option now costs this many % more than its sellers were paid = "deep under water"
BE_CLOSE = 50.0         # points from the index to the sellers' break-even level
BE_FAR = 100.0
OI_STEADY = 1.0         # % change of the side's open interest near the index over 15 minutes, either way = "steady"

LABELS = {
    "strike_sellers": {"profit": "sellers of your option are in profit (it costs no more than they were paid)",
                       "under": "sellers are losing a little (it costs up to 25 % more than they were paid)",
                       "deep": "sellers are losing heavily (it costs over 25 % more than they were paid)"},
    "side_sellers": {"neither": "neither side's sellers are losing",
                     "yours": "the sellers on your side are the ones losing (or losing more)",
                     "other": "the sellers on the other side are the ones losing (or losing more)"},
    "breakeven": {"close": "sellers' break-even is within 50 points of the index, or already passed",
                  "mid": "sellers' break-even is 50 to 100 points away",
                  "far": "sellers' break-even is more than 100 points away"},
    "adding_closing": {"closing": "positions on your side are being closed (down 1 % or more in 15 minutes)",
                       "steady": "positions on your side are steady (within 1 % in 15 minutes)",
                       "adding": "positions on your side are being added (up 1 % or more in 15 minutes)"},
}
TITLES = {"strike_sellers": "Sellers of your option", "side_sellers": "Both sides' sellers now",
          "breakeven": "Where your sellers start losing", "adding_closing": "Sellers adding or closing"}
ORDER = ("strike_sellers", "side_sellers", "breakeven", "adding_closing")


def _num(x):
    """a finite float, or None."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if np.isfinite(x) else None


def _cr(x):
    return "₹{:,.0f} cr".format(abs(x))


def _pl(x):
    """a side's running result in words."""
    return ("losing " if x < 0 else "in profit by ") + _cr(x)


def _blank(rid, why):
    return {"id": rid, "title": TITLES[rid], "bin": None, "value": "no reading yet", "says": why}


def _trade(trade):
    t = trade if isinstance(trade, dict) else {}
    side = str(t.get("side") or "").upper()
    if side not in ("CE", "PE"):
        return None
    return {"side": side, "own": "call" if side == "CE" else "put", "opp": "put" if side == "CE" else "call",
            "strike": _num(t.get("strike")), "entry": _num(t.get("entry"))}


def _own_row(view, t):
    """the money map's figures for the trade's own strike and side, or {}."""
    if t["strike"] is None:
        return {}
    for r in view.get("rows") or ():
        try:
            if isinstance(r, dict) and float(r.get("k")) == t["strike"]:
                c = r.get("c" if t["side"] == "CE" else "p")
                return c if isinstance(c, dict) else {}
        except (TypeError, ValueError):
            continue
    return {}


def _strike_sellers(view, t):
    rid = "strike_sellers"
    c = _own_row(view, t)
    cost, px, pnl = _num(c.get("cost")), _num(c.get("px")), _num(c.get("pnl_cr"))
    if cost is None or px is None or cost <= 0 or px <= 0:
        return _blank(rid, "The money map has no price or no average for this strike yet, so the sellers' position cannot be read.")
    dear = 100.0 * (px - cost) / cost
    b = "profit" if dear <= 0 else ("under" if dear <= DEAR_DEEP else "deep")
    name = "{:,.0f} {}".format(t["strike"], t["own"])
    week = " (this week's count started today, so the average is today's only)" if view.get("book_from") and view.get("book_from") == view.get("day") else ""
    money = "" if pnl is None else ", {} on this strike".format(_pl(pnl))
    if b == "profit":
        value = "paid ₹{:.1f}, now ₹{:.1f} ({:.0f} % cheaper)".format(cost, px, -dear)
        says = "The people who sold the {} were paid ₹{:.1f} on average and it now costs ₹{:.1f}, so they are sitting in profit{} and nothing is pressing them to buy back{}.".format(name, cost, px, "" if pnl is None else " ({} on this strike)".format(_cr(pnl)), week)
    else:
        value = "paid ₹{:.1f}, now ₹{:.1f} ({:.0f} % dearer)".format(cost, px, dear)
        says = "The people who sold the {} were paid ₹{:.1f} on average and it now costs ₹{:.1f}, so they are {} under water{}; that mostly records the move the index has already made{}.".format(
            name, cost, px, "a little" if b == "under" else "deep", money, week)
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says}


def _side_sellers(view, t):
    rid = "side_sellers"
    o, p = view.get(t["own"]), view.get(t["opp"])
    o, p = (o if isinstance(o, dict) else {}), (p if isinstance(p, dict) else {})
    op, pp = _num(o.get("pnl_cr")), _num(p.get("pnl_cr"))
    if op is None or pp is None:
        return _blank(rid, "The money map has no total for the two sides yet.")
    if op >= 0 and pp >= 0:
        b = "neither"
    else:
        b = "yours" if op < pp else "other"

    def part(name, pnl, d):
        col = _num(d.get("collected_cr"))
        share = " ({:.0f} % of the ₹{:,.0f} cr they were paid)".format(100.0 * abs(pnl) / col, col) if col and col > 0 else ""
        return "{} sellers {}{}".format(name, _pl(pnl), share)

    value = "{} · {}".format(part(t["own"], op, o), part(t["opp"], pp, p))
    if b == "neither":
        says = "Taken together, neither the {} sellers nor the {} sellers are losing near the index, so no side is being forced to buy back.".format(t["own"], t["opp"])
    elif b == "yours":
        says = "The {} sellers, the side you are buying from, are the ones under water ({}), which usually means the index has already moved your way before this entry.".format(t["own"], _cr(op))
    else:
        says = "The {} sellers, the other side from your trade, are the ones under water ({}), which usually means the index has lately moved against the way you are buying.".format(t["opp"], _cr(pp))
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says}


def _breakeven(view, t):
    rid = "breakeven"
    c = _own_row(view, t)
    cost, F, k = _num(c.get("cost")), _num(view.get("F")), t["strike"]
    if cost is None or F is None or k is None or cost <= 0 or F <= 0:
        return _blank(rid, "The money map has no average price for this strike yet, so the sellers' break-even cannot be placed.")
    call = t["side"] == "CE"
    be = k + cost if call else k - cost
    dist = (be - F) if call else (F - be)          # points the index still has to go your way; negative = already past
    b = "close" if dist < BE_CLOSE else ("mid" if dist <= BE_FAR else "far")
    way, word = ("above", "rise") if call else ("below", "fall")
    mine = ""
    if t["entry"] is not None and t["entry"] > 0:
        mine = "; held to expiry, your own break-even would be {:,.0f}".format(k + t["entry"] if call else k - t["entry"])
    if dist < 0:
        value = "{:,.0f} · the index is already {:.0f} points {} it".format(be, -dist, way)
        says = "If the index settled where it is now, the sellers of your strike would already lose: their break-even is {:,.0f} and the index is {:.0f} points {} it{}.".format(be, -dist, way, mine)
    else:
        value = "{:,.0f} · {:.0f} points {} the index".format(be, dist, way)
        says = "The sellers of your strike lose at settlement only if the index ends {} {:,.0f}, a {} of {:.0f} points from here{}.".format(way, be, word, dist, mine)
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says}


def _adding_closing(view, prev, t):
    rid = "adding_closing"
    o = view.get(t["own"])
    now = _num((o if isinstance(o, dict) else {}).get("near_oi"))
    p15 = (prev or {}).get(15) if isinstance(prev, dict) else None
    then = _num((p15 if isinstance(p15, dict) else {}).get("co" if t["own"] == "call" else "po"))
    if now is None or then is None or then <= 0:
        return _blank(rid, "Fewer than 15 minutes of open interest exist yet, so it cannot be said whether sellers are adding or closing.")
    chg = 100.0 * (now - then) / then
    b = "closing" if chg <= -OI_STEADY else ("adding" if chg >= OI_STEADY else "steady")
    d = _num(_own_row(view, t).get("d_oi"))
    own_k = "" if d is None else " · open interest at your strike {}{:,.1f} lakh today".format("+" if d >= 0 else "−", abs(d) / 1e5)
    value = "{} positions near the index {}{:.1f} % in 15 min{}".format(t["own"], "+" if chg >= 0 else "−", abs(chg), own_k)
    if b == "closing":
        says = "Open {} positions within 400 points of the index fell {:.1f} % in the last 15 minutes: positions on your side are being closed, which is what usually happens behind a move that has already run.".format(t["own"], -chg)
    elif b == "adding":
        says = "Open {} positions within 400 points of the index rose {:.1f} % in the last 15 minutes: fresh selling is still coming in on the side you are buying.".format(t["own"], chg)
    else:
        says = "Open {} positions within 400 points of the index have barely changed in the last 15 minutes ({}{:.1f} %): the sellers on your side are neither adding nor leaving.".format(t["own"], "+" if chg >= 0 else "−", abs(chg))
    return {"id": rid, "title": TITLES[rid], "bin": b, "value": value, "says": says}


def readings(view, prev, trade):
    """view: money map view dict; prev: {5:..,15:..,30:..} or {}; trade: {"side","strike","entry","book"}.
    Returns a list of dicts, one per reading, in display order:
    {"id", "title", "bin" (None when it cannot be read), "value", "says"}."""
    t = _trade(trade)
    if not isinstance(view, dict) or not view.get("ok", True) or not view.get("rows") or t is None:
        why = "The money map has no open-interest picture yet." if t is not None else "No trade side was given, so the sellers cannot be picked out."
        return [_blank(rid, why) for rid in ORDER]
    out = []
    for rid, fn in (("strike_sellers", lambda: _strike_sellers(view, t)), ("side_sellers", lambda: _side_sellers(view, t)),
                    ("breakeven", lambda: _breakeven(view, t)), ("adding_closing", lambda: _adding_closing(view, prev, t))):
        try:
            out.append(fn())
        except Exception:                      # a picture must never break the panel
            out.append(_blank(rid, "This reading could not be worked out from the money map at this minute."))
    return out
