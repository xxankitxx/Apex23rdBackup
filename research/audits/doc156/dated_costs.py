"""2026 Doc 156 sensitivity for a fixed decision path, independent of the frozen scorer.

No inputs are opened here. Carry exact model cash through each account. Depth
is observable only at a sampled instant and cannot establish broker execution.
"""
from datetime import date
from decimal import Decimal as D


LOT = 65
MODES = ("fees", "touch", "stress", "depth")


def freeze_units(day):
    d = date.fromisoformat(day)
    if not date(2026, 10, 5) <= d <= date(2026, 12, 31):
        raise ValueError("outside dated 2026 study")
    return 3510 if d < date(2026, 11, 2) else 1755


def charge(day, qty, value, buy):
    if not isinstance(qty, int) or qty <= 0 or qty % LOT:
        raise ValueError("expected whole lots")
    limit = freeze_units(day)
    orders = (qty + limit - 1) // limit
    value = number(value)
    service = D(20 * orders) + value * D("0.0003563")
    return service * D("1.18") + value * (D("0.00003") if buy else D("0.0015"))


def number(x, *, zero=False):
    if isinstance(x, bool) or not isinstance(x, (float, int, str, D)):
        raise ValueError("missing price or time")
    try:
        v = D(str(x))
    except ArithmeticError as ex:
        raise ValueError("malformed price or time") from ex
    if not v.is_finite() or v < 0 or (not zero and not v):
        raise ValueError("invalid price or time")
    return v


def fresh(age):
    if number(age, zero=True) > 5:
        raise ValueError("stale quote or depth")


def ladder(event, trade, buy, top):
    if (not event or event.get("aligned") is not True or not trade.get("key")
            or event.get("key") != trade["key"]):
        raise ValueError("missing or unverified depth")
    if abs(number(event.get("t")) - number(trade["t_in" if buy else "t_out"])) > D(".01"):
        raise ValueError("different depth time")
    fresh(event.get("depth_age"))
    fresh(event.get("age"))
    bid, ask = number(event.get("bid")), number(event.get("ask"))
    if ask < bid or abs((ask if buy else bid) - top) > D(".011"):
        raise ValueError("inconsistent depth quote")
    levels = []
    for px, count in event.get("levels") or ():
        px = number(px)
        if type(count) is not int or count <= 0:
            raise ValueError("invalid visible quantity")
        if levels and (px < levels[-1][0] if buy else px > levels[-1][0]):
            raise ValueError("unordered book")
        levels.append((px, count))
    if not levels or abs(levels[0][0] - top) > D(".011"):
        raise ValueError("depth top mismatch")
    return levels


def sweep(levels, quantity):
    value = D(0)
    for price, count in levels:
        taken = min(count, quantity)
        value += price * taken
        quantity -= taken
        if not quantity:
            return value, True
    # A price lower bound for the *affordability test only*. Never a fill.
    return value + levels[-1][0] * quantity, False


def price(day, trade, cash, mode, pair):
    if mode not in MODES:
        raise ValueError("unsupported pricing mode")
    cash = number(cash)
    if mode == "fees":
        ask, bid = number(trade.get("entry")), number(trade.get("exit"))
    else:
        ask, bid = number(trade.get("entry_ask")), number(trade.get("exit_bid"))
        if number(trade.get("entry_bid")) > ask or number(trade.get("exit_ask")) < bid:
            raise ValueError("crossed quotes")
        fresh((pair[0] or {}).get("age", trade.get("trade_age_in")))
        fresh(trade.get("exit_quote_age"))
        if mode == "stress":
            ask *= D("1.0025")
            bid *= D(".9975")
    if mode == "depth":
        buys, sells = ladder(pair[0], trade, True, ask), ladder(pair[1], trade, False, bid)
        ask = buys[0][0]
    else:
        maximum = int(cash // ask) + LOT
        buys, sells = [(ask, maximum)], [(bid, maximum)]

    def paid(units):
        value, seen = sweep(buys, units)
        return value + charge(day, units, value, True), value, seen

    # Increasing buy prices and monotone fees permit a search in whole lots.
    low, high = 0, int(cash // (LOT * ask)) + 1
    while low + 1 < high:
        mid = (low + high) // 2
        if paid(mid * LOT)[0] > cash:
            high = mid
        else:
            low = mid
    if not low:
        raise ValueError("one lot unaffordable")
    q = low * LOT
    debit, bought, visible = paid(q)
    if not visible:
        raise ValueError("insufficient buy levels")
    if debit > cash or paid(q + LOT)[0] <= cash:
        raise ArithmeticError("whole-lot affordability failed")
    sold, visible = sweep(sells, q)
    if not visible:
        raise ValueError("insufficient sell levels")
    sell_fee = charge(day, q, sold, False)
    pnl = sold - sell_fee - debit
    return dict(qty=q, paid=bought, proceeds=sold, charges=debit - bought + sell_fee,
                pnl=pnl, capital=cash + pnl)


def ledger(day, label, trades, quotes, opening):
    """No missing leg may become zero P&L, or finance another trade."""
    limit = freeze_units(day)
    balances = {m: number(opening) for m in MODES}
    issues, rows = {}, []
    previous = D(0)
    for n, trade in enumerate(trades, 1):
        start = number(trade.get("t_in"))
        end = number(trade.get("t_out"))
        if not previous <= start <= end:
            raise ValueError("trade order inconsistent")
        previous = end
        pair = [quotes.get((label, trade["t_in"], kind)) for kind in ("buy", "sell")]
        row = dict(day=day, account=label, n=n, contract=trade.get("key"), freeze_qty=limit)
        for m in MODES:
            if m not in issues:
                try:
                    result = price(day, trade, balances[m], m, pair)
                except ValueError as error:
                    issues[m] = f"trade {n} {error}"
                else:
                    balances[m] = result["capital"]
                    row.update({m+"_"+k: v for k, v in result.items()})
            if m in issues:
                row[m+"_issue"] = issues[m]
        rows.append(row)
    daily = dict(day=day, account=label, trades=len(trades), freeze_qty=limit)
    for m in MODES:
        daily[m] = None if m in issues else balances[m] - number(opening)
        daily[m+"_issue"] = issues.get(m)
    return daily, rows
