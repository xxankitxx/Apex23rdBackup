"""Prices an account could have had, for its own whole quantity (23 Dec, docs/179 F-01 and F-18).

Until 22 Dec a Conductor account booked the source book's price: the last traded print, for any quantity, with no
charges, and its capital grew on that. From config.TRUE_FILLS_FROM an account books, for each leg, the best evidence
there is, and says which it used:

  "sweep"  its whole quantity walked through the visible order book (asks to buy, bids to sell), on a book frame
           no older than the signal. This is the normal case.
  "touch"  the best ask (buy) or best bid (sell) of a fresh quote, when the five visible levels do not cover the
           quantity or the frame fails a timing check. Kinder than a real order of that size would get.
  "ltp"    the source book's print, when there is no fresh quote at all. Not a price anyone was offered; such a
           leg is counted and shown as unpriced.

Charges (summit_entry.fees) come off the result, and the quantity is the largest whole-lot order the cash can pay
for INCLUDING the buy charges. The source book's own trade, its signals and its exits are not touched.

On the account's trade the old fields keep their old meaning: entry, exit, pnl_pts, pnl_rs and ret_pct are the
source's prices before charges, so every rule that reads them (rests after a loss, same side after a loss, the
plan's stops and targets, the late take) decides exactly as it did. The new fields carry the money: fill_entry,
fill_exit, fees_rs and net_rs. The account's CAPITAL, and so the size of its next order, moves by net_rs.
"""
from .. import config
from .summit_entry import fees, finite, fresh, funded_buy

SWEEP, TOUCH, LTP = "sweep", "touch", "ltp"


def active(day):
    return str(day) >= config.TRUE_FILLS_FROM


def _afford(cash, px, day):
    """Largest whole-lot quantity whose cost and buy charges fit the cash, or 0."""
    lots = config.all_in_lots(cash, px)
    while lots > 0:
        q = lots * config.LOT_SIZE
        if q * px + fees(q, q * px, True, day) <= cash + 1e-8:
            return q
        lots -= 1
    return 0


def after_costs(t, day):
    """A closed trade's result in 100 of what was paid: bought at the offer, sold at the bid, charges off. None when a
    quote was not saved. DISPLAY ONLY (24 Dec): no book, rule or account reads it; ret_pct stays the rules' number."""
    if t.get("true_fill"):
        net, a, q = t.get("net_rs"), t.get("fill_entry"), t.get("qty")
        return 100.0 * net / (a * q) if finite(net) and finite(a) and a > 0 and q else None
    a, b, q = t.get("entry_ask"), t.get("exit_bid"), t.get("qty")
    if not (finite(a) and finite(b) and a > 0 and b > 0 and q):
        return None
    return 100.0 * ((b - a) * q - fees(q, a * q, True, day) - fees(q, b * q, False, day)) / (a * q)


def _floor(signal, px, day):
    """The price to book for a purchase: the source's own print when it is above the offer. The feed repeats the old bid
    and ask in every price-only packet, so an offer the print has already passed is an old one (docs/195 check)."""
    return signal if str(day) >= config.FILL_FLOOR_FROM and finite(signal) and signal > px else px


def _note(why, text):
    """Say why a better basis was not used (docs/181 section 2). `why` is the caller's list, or None."""
    if why is not None:
        why.append(text)


def buy(ctx, quote, spos, cash, day, why=None):
    """(qty, price, buy charges, basis) for the account's all-in purchase of the source's contract, or None when
    not even one lot can be paid for. Never raises: a reading that cannot be taken falls to the next basis.
    `why`, when given a list, receives one plain reason for each better basis that could not be used; it changes
    nothing about the price chosen."""
    signal = float(spos["entry"])
    if not finite(cash) or cash <= 0:
        return None
    try:
        from .summit_net import _snapshot
        if quote is None:
            _note(why, "no quote for the contract")
        elif spos.get("t_in") != ctx.get("now_s"):
            _note(why, "not priced at the signal moment")
        frame = (_snapshot(ctx, quote, spos, spos.get("trigger_t"))
                 if quote is not None and spos.get("t_in") == ctx.get("now_s") else None)
        if not frame and quote is not None and spos.get("t_in") == ctx.get("now_s"):
            _note(why, "no order-book frame passed the timing checks at the signal")
        order = funded_buy(quote, frame[0], cash, day) if frame else None
        if order:
            q, px, fee = order
            paid = _floor(signal, px, day)
            if paid == px:
                return int(q), float(px), float(fee), SWEEP
            q = _afford(cash, paid, day)
            return (q, paid, fees(q, q * paid, True, day), SWEEP) if q else None
        if frame:
            _note(why, "the visible levels do not cover the affordable quantity")
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, ArithmeticError):
        _note(why, "the order-book reading failed")
    try:
        usable = bool(fresh(quote)) and not (ctx.get("blackout") or {}).get("on")
    except (TypeError, ValueError, AttributeError):
        usable = False
    if not usable:
        _note(why, "data guard on" if (ctx.get("blackout") or {}).get("on") else "no fresh two-sided quote")
    px, basis = (_floor(signal, float(quote["ask"]), day), TOUCH) if usable else (signal, LTP)
    if not finite(px) or px <= 0:
        return None
    q = _afford(cash, px, day)
    if not q:
        return None
    return q, px, fees(q, q * px, True, day), basis


def sell(ctx, quote, pos, signal, why=None):
    """(price, basis) for the account's sale of its whole position. `signal` is the price the exit was decided or
    copied at (the source's print); it is the last resort. `why` as in buy()."""
    if pos.get("exit_basis") == "visible_bid_vwap":   # the late take, Pressure: already a full-size bid sweep
        return float(signal), SWEEP
    try:
        from .summit_net import depth_mark
        if quote is None:
            _note(why, "no quote for the contract")
        px = depth_mark(ctx, quote, pos, buy=False) if quote is not None else None
        if px is not None and finite(px) and px > 0:
            return float(px), SWEEP
        if quote is not None:
            _note(why, "no order-book frame covers the whole quantity within the timing checks")
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, ArithmeticError):
        _note(why, "the order-book reading failed")
    try:
        blackout = (ctx.get("blackout") or {})
        if fresh(quote) and not (blackout.get("on") and not blackout.get("exits_ok", False)):
            bid, ltp = float(quote["bid"]), quote.get("ltp")
            # a bid under half the last price is a resting junk order or a torn quote (conductor._sale_price)
            if not finite(ltp) or ltp <= 0 or bid >= 0.5 * ltp:
                return bid, TOUCH
            _note(why, "best bid under half the last price")
        else:
            _note(why, "data guard on" if blackout.get("on") else "no fresh two-sided quote")
    except (TypeError, ValueError, AttributeError):
        _note(why, "the quote could not be read")
    return float(signal), LTP


def legs(trades):
    """{"sweep": n, "touch": n, "ltp": n} over both legs of the closed true-fill trades; None when there are none."""
    out = {SWEEP: 0, TOUCH: 0, LTP: 0}
    seen = False
    for t in trades:
        if not t.get("true_fill") or t.get("adjustment"):
            continue
        seen = True
        for k in ("fill_in", "fill_out"):
            if t.get(k) in out:
                out[t[k]] += 1
    return out if seen else None
