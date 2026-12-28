"""One cost-carrying estimate per paper account, evaluated only on fills.

Use the account's own decision times. A missing leg makes subsequent capital
unknown. Never assume a partial order, use a later quote, or change a signal.
"""
from .. import config
from .summit_entry import evidence_row, fees, finite, fresh, funded_buy, visible_bid


def balance(trades):
    if not trades:
        return config.START_CAPITAL
    last = trades[-1]
    if last.get("adjustment"):
        return None
    entry = last.get("funded")
    if not isinstance(entry, dict) or entry.get("missing"):
        return None
    cash = entry.get("balance")
    return cash if finite(cash) else None


def _snapshot(ctx, quote, pos, earliest):
    i = evidence_row(quote, pos["key"])
    if (i is None or not finite(earliest) or earliest <= 0 or not fresh(quote)
            or (ctx.get("blackout") or {}).get("on")):
        return None
    snap = ctx.get("entry_snap")
    if snap is None:
        snap = ctx["_m"].snap
    now = ctx["now_s"]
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
                                 or received < round(earliest * 1e9)):
        return None
    if now - quote["age"] < earliest or stamp < round(earliest * 1e9):
        return None
    return snap, stamp


def _exit_earliest(ctx, pos):
    """Check both exit estimates against the original fill and decision."""
    if pos.get("stale_exit") or pos.get("unresolved") or pos.get("late_source_exit"):
        return None
    opened, now = pos["t_in"], ctx["now_s"]
    # An immediate close has no staged request. paper.close_trade passes a
    # position before adding t_out for one estimate and a closed trade for the
    # other. When present, the saved sale time must match this exact frame.
    decision = pos.get("exit_trigger_t", opened)
    if (not finite(opened) or not finite(decision) or not finite(now)
            or not 0 < opened <= decision <= now or pos.get("t_out", now) != now):
        return None
    return decision


def depth_mark(ctx, quote, pos, *, buy):
    """Fixed paper size, with the same timing checks as the funded estimate.
    This mark is evidence only. It never delays, authorizes or prices a paper trade.
    """
    from .summit_entry import sweep
    try:
        earliest = pos.get("trigger_t") if buy else _exit_earliest(ctx, pos)
        if buy and (earliest is None or pos["t_in"] != ctx["now_s"]):
            return None
        frame = _snapshot(ctx, quote, pos, earliest)
        if not frame:
            return None
        return sweep(frame[0], quote["id"], pos["qty"], buy, quote["ask" if buy else "bid"])
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, ArithmeticError):
        return None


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
        earliest = _exit_earliest(ctx, trade)
        if earliest is None or entry["start"] != balance(book.trades):
            return dict(entry, missing="exit timing or balance")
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


def dashboard_totals(book):
    """Display-only closed paper fills after charges and separately priced depth.
    Compute once per changed account. A missing depth leg never enters the cash ledger.
    """
    return _dashboard_costs(book)[0]


def dashboard_summary(book):
    """The comparison row counts non-None marks, accounting counts finite marks."""
    out, count, net = _dashboard_costs(book)
    if count and count == len(book.trades) and net is None:
        # Preserve legacy behaviour for invalid values, including a fault
        # for non-addable marks, without changing dashboard_totals.
        net = round(sum(t.get("depth_net_estimate") for t in book.trades), 2)
    return out, count, net


def _dashboard_costs(book):
    trades = book.trades
    cached = getattr(book, "_display_costs", None)
    if not trades:
        if cached:
            book._display_costs = None
        return None, 0, None
    day, capital = book.day, book.capital
    if cached and cached[0] == day and cached[1] == capital and len(cached[2]) == len(trades):
        # Check order, identity and each revision without rebuilding a key
        # on every publish. Retaining the trades prevents object ID reuse.
        for trade, (previous, revision) in zip(trades, cached[2]):
            if trade is not previous or trade._rev != revision:
                break
        else:
            return cached[3]
    revisions = tuple((t, getattr(t, "_rev", None)) for t in trades)
    count = 0
    priced, paper = [], []
    for trade in trades:
        if trade.get("adjustment"):
            continue
        costed = trade.get("depth_net_estimate")
        if costed is not None:
            count += 1
        if finite(costed):
            priced.append(costed)
        q = trade.get("qty")
        buy_px, sell_px = trade.get("entry"), trade.get("exit")
        if not all(finite(x) and x > 0 for x in (q,buy_px,sell_px)) or int(q) != q:
            continue
        paper.append(q * (sell_px-buy_px) - fees(int(q),q*buy_px,True,book.day)
                     - fees(int(q),q*sell_px,False,book.day))
    latest = trades[-1]
    pending = None
    if (not any(latest.get(k) for k in ("adjustment","late_source_exit","unresolved","stale_exit"))
            and not finite(latest.get("depth_net_estimate"))
            and finite(latest.get("depth_buy")) and latest["depth_buy"] > 0
            and latest.get("exit_trigger_t") and latest.get("t_out")):
        pending = {k:latest.get(k) for k in ("key","t_in","exit_trigger_t","t_out","qty","depth_buy")}
    out = dict(pending=pending, paper_net=round(sum(paper),2) if len(paper)==len(trades) else None,
               paper_count=len(paper), depth_subtotal=round(sum(priced),2) if priced else None,
               depth_count=len(priced))
    result = out, count, out["depth_subtotal"] if len(priced) == len(trades) else None
    if hasattr(book, "__dict__"):
        # Plain dictionaries cannot prove the contents are unchanged.
        book._display_costs = ((day, capital, revisions, result)
                               if all(rev is not None for _, rev in revisions) else None)
    return result
