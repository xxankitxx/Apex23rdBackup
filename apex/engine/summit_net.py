"""One cost-carrying estimate per paper account, evaluated only on fills.

Use the account's own decision times. A missing leg makes subsequent capital
unknown. Never assume a partial order, use a later quote, or change a signal.
"""
from .. import config
from .summit_entry import fees, finite, fresh, funded_buy, visible_bid


def balance(trades):
    if not trades:
        return config.START_CAPITAL
    last = trades[-1]
    if last.get("adjustment"):
        return None
    cash = (last.get("funded") or {}).get("balance")
    return cash if finite(cash) else None


def _snapshot(ctx, quote, pos, earliest):
    if (not fresh(quote) or quote.get("key") != pos["key"] or
            (ctx.get("blackout") or {}).get("on")):
        return None
    snap = ctx.get("entry_snap")
    if snap is None:
        snap = ctx["_m"].snap
    i, now = quote["id"], ctx["now_s"]
    if i < 0:
        return None
    stamp = int(snap["depth_ns"][i])
    if stamp <= 0 or not 0 <= now - stamp / 1e9 <= 5:
        return None
    # Cross-check the actual receipt time when the adapter supplies it.
    try:
        receipts = snap["recv_ns"]
    except (KeyError, ValueError):
        receipts = None  # legacy array with no receipt field
    received = int(receipts[i]) if receipts is not None else None
    if received is not None and (received <= 0 or not 0 <= now-received/1e9 <= 5
                                 or (earliest is not None and received < round(earliest * 1e9))):
        return None
    if earliest is not None and (now - quote["age"] < earliest or stamp < round(earliest * 1e9)):
        return None
    return snap, stamp


def buy(book, ctx, quote, pos):
    try:
        cash = balance(book.trades)
        if cash is None:
            return dict(missing="earlier balance")
        frame = _snapshot(ctx, quote, pos, pos.get("trigger_t"))
        if frame is None or pos["t_in"] != ctx["now_s"]:
            return dict(missing="entry timing or quote")
        snap, stamp = frame
        order = funded_buy(quote, snap, cash, book.day)
        if not order:
            return dict(missing="ask coverage or affordability")
        q, ask, fee = order
        return dict(start=cash, qty=q, buy=ask, buy_ns=stamp, buy_fee=fee,
                    unused=round(cash - q * ask - fee, 2))
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, ArithmeticError):
        return dict(missing="invalid entry inputs")


def sell(book, ctx, quote, trade):
    entry = trade.get("funded")
    if not isinstance(entry, dict) or entry.get("missing"):
        return entry if isinstance(entry, dict) else dict(missing="entry record")
    try:
        q = entry["qty"]
        if (trade.get("stale_exit") or trade.get("unresolved") or trade.get("late_source_exit")
                or entry["start"] != balance(book.trades)):
            return dict(entry, missing="exit timing or balance")
        earliest = max(trade["t_in"], trade.get("exit_trigger_t") or 0)
        frame = _snapshot(ctx, quote, trade, earliest)
        bid = visible_bid(ctx, quote, q, earliest) if frame else None
        if bid is None:
            return dict(entry, missing="exit timing or bid coverage")
        fee = fees(q, q * bid, False, book.day)
        net = round(q * (bid - entry["buy"]) - entry["buy_fee"] - fee, 2)
        return dict(entry, sell=bid, sell_fee=fee, sell_ns=frame[1], net=net,
                    balance=round(entry["start"] + net, 2))
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, ArithmeticError):
        return dict(entry, missing="invalid exit inputs")
