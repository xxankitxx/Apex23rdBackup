"""One read-only, daily cash ledger per observed paper book.

Conductors already size and charge their own orders. Gross signal books need
an independent cash path, priced on each fill's frame. A missed or unpriced
leg invalidates all later sizing. Never repair it with a subsequent quote.
"""

from apex import config
from apex.engine import truefill
from apex.engine.summit_net import depth_mark
from apex.engine.summit_entry import fees, finite, fresh


_PRICED = (truefill.SWEEP, truefill.TOUCH)


def _identity(p):
    return p.get("key"), p.get("src"), p.get("t_in"), p.get("entry"), bool(p.get("true_fill"))


def _quote(ctx, key):
    o = ctx["by_key"].get(key)
    if not fresh(o) or o.get("key") != key:
        raise ValueError("missing, stale or mismatched quote")
    return o


class NetLedger:
    def __init__(self, day):
        self.day = day
        self.trades = []
        self._cash = config.START_CAPITAL
        self._seen = self._unaffordable = 0
        self._held = None
        self._open = self._pending = False
        self._issue = ""
        self._peaks = None

    def update(self, book, ctx):
        """Observe after the native book step, including any risk-only step."""
        pos, ctl = book.pos, book.ctl
        self._open = bool(pos)
        self._pending = bool(ctl.get("pending_entry") or ctl.get("owner")
                             or ctl.get("takeover_wait") or (pos and pos.get("pending")))
        if self._issue:
            return
        try:
            if book.day != self.day or len(book.trades) < self._seen:
                raise ValueError("session or trade history changed")
            # A takeover can settle the old order and buy the next on one frame.
            # A round trip can also arrive closed without an intervening step.
            while self._seen < len(book.trades):
                t = book.trades[self._seen]
                self._observe_entry(book, t, ctx)
                self._close(t, ctx)
                self._held = None
                self._seen += 1
            if pos:
                self._observe_entry(book, pos, ctx)
                if self._held["qty"]:
                    self._observe_marks(ctx)
            elif self._held:
                raise ValueError("holding disappeared without a close")
        except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
            self._issue = f"Order {self._seen + 1}: {exc}"

    def _observe_entry(self, book, p, ctx):
        if self._held:
            if _identity(self._held) != _identity(p):
                raise ValueError("holding replaced without a matching close")
            return
        self._peaks = {"print": None, "full_bid": None, "invalid": 0}
        key, src, opened, entry, native = _identity(p)
        if not isinstance(key, str) or not key or not finite(opened) or opened != ctx["now_s"]:
            raise ValueError("missing entry frame")
        if not finite(entry) or entry <= 0:
            raise ValueError("invalid entry price")
        if book.p.get("conductor") and truefill.active(self.day) and not native:
            raise ValueError("missing account fill")
        order = dict(key=key, src=src, t_in=opened, entry=entry,
                     true_fill=native, capital_before=self._cash)
        if native:
            q, paid, charge, basis = (p[k] for k in ("qty", "fill_entry", "buy_fee", "fill_in"))
            why = p.get("fill_in_why")
        else:
            quote = _quote(ctx, key)
            if (ctx.get("blackout") or {}).get("on"):
                raise ValueError("unpriced entry in blackout")
            notes = []
            buy = truefill.buy(ctx, quote, p, self._cash, self.day, notes)
            if buy is None:
                # An otherwise valid signal can exceed this ledger's buying
                # power. Track it through its close without spending cash.
                self._unaffordable += 1
                self._held = dict(order, qty=0)
                return
            q, paid, charge, basis = buy
            why = "; ".join(notes) or None
        if basis not in _PRICED or not finite(paid) or paid <= 0:
            raise ValueError("unpriced entry")
        if (type(q) is not int or q <= 0 or q % config.LOT_SIZE
                or not finite(charge) or charge < 0 or q * paid + charge > self._cash + .005):
            raise ValueError("invalid or unfunded quantity")
        if native and charge != round(fees(q, q * paid, True, self.day), 2):
            raise ValueError("account buy fee did not reconcile")
        self._held = dict(order, qty=q, fill_entry=paid, buy_fee=round(charge, 2),
                          fill_in=basis, fill_in_why=why)

    def _observe_marks(self, ctx):
        """Worker-only evidence. Never value the holding or change a fill here."""
        order, marks = self._held, self._peaks
        try:
            now = ctx["now_s"]
            if not finite(now) or now <= order["t_in"] or (ctx.get("blackout") or {}).get("on"):
                return
            quote = ctx["by_key"].get(order["key"])
            if not fresh(quote) or quote.get("key") != order["key"] or now - quote["age"] <= order["t_in"]:
                return
            ltp, stamp = quote.get("ltp"), quote.get("ltt")
            # LTP remains a print, never a full-quantity exit. A new packet
            # with a pre-entry trade does not establish an in-trade high.
            if (finite(ltp) and ltp > 0 and finite(stamp) and order["t_in"] < stamp <= now
                    and now - stamp <= 5 and (not marks["print"] or ltp > marks["print"][0])):
                marks["print"] = (ltp, now, stamp)
            # A whole-quantity sweep cannot beat the best visible bid. Avoid
            # repeating depth work when even the first level cannot improve it.
            if marks["full_bid"] and quote["bid"] <= marks["full_bid"][0]:
                return
            bid = depth_mark(ctx, quote, order, buy=False)
            if finite(bid) and 0 < bid <= quote["bid"] + .000001 and (
                    not marks["full_bid"] or bid > marks["full_bid"][0]):
                stamp = int(ctx["entry_snap"]["depth_ns"][quote["id"]]) / 1e9
                if order["t_in"] < stamp <= now:
                    marks["full_bid"] = (bid, now, stamp)
        except (KeyError, IndexError, TypeError, ValueError, ArithmeticError, AttributeError):
            # A malformed observation must never invalidate the cash ledger.
            marks["invalid"] += 1

    def _observed(self, order, end):
        out = {"invalid": self._peaks["invalid"]}
        for key in ("print", "full_bid"):
            mark = self._peaks[key]
            if not mark or not order["t_in"] < mark[1] < end:
                out[key] = None
                continue
            px, at, source = mark
            q = order["qty"]
            net = round(q * (px - order["fill_entry"]) -
                        (order["buy_fee"] + fees(q, q * px, False, self.day)), 2)
            out[key] = dict(price=px, at=at, source=source, indicative_net=net)
        return out

    def _close(self, t, ctx):
        order = self._held
        q = order["qty"]
        if not q:
            return
        for flag in ("adjustment", "unresolved", "unpriced", "stale_exit", "late_source_exit"):
            if t.get(flag):
                raise ValueError(flag)
        if not finite(t.get("t_out")) or not order["t_in"] <= t["t_out"] == ctx["now_s"]:
            raise ValueError("missing exit frame")
        if not finite(t.get("exit")) or t["exit"] <= 0:
            raise ValueError("invalid exit price")
        if order["true_fill"]:
            sold, basis, why = t["fill_exit"], t["fill_out"], t.get("fill_out_why")
        else:
            notes = []
            # A source's exit_basis may refer to a sweep at its gross size.
            # Always read the bids afresh for our own whole quantity.
            pos = dict(t, qty=q, exit_basis=None)
            sold, basis = truefill.sell(ctx, _quote(ctx, order["key"]), pos, t["exit"], notes)
            why = "; ".join(notes) or None
        if basis not in _PRICED or not finite(sold) or sold <= 0:
            raise ValueError("unpriced exit")
        # Match paper.close_trade's rounding order, including the buy fee
        # rounded at entry. Native money is checked, never charged a second time.
        charge = order["buy_fee"] + fees(q, q * sold, False, self.day)
        net = round(q * (sold - order["fill_entry"]) - charge, 2)
        after = round(self._cash + net, 2)
        if not finite(after) or not finite(charge):
            raise ValueError("invalid balance")
        if order["true_fill"] and (t["qty"] != q or t["net_rs"] != net
                                   or t["fees_rs"] != round(charge, 2) or t["capital_after"] != after):
            raise ValueError("account cash did not reconcile")
        self.trades.append(dict(order, t_out=t["t_out"], exit=t["exit"], reason=t.get("reason"),
                                fill_exit=sold, fill_out=basis, fill_out_why=why,
                                fees_rs=round(charge, 2), net_rs=net, capital_after=after,
                                observed_peaks=self._observed(order, t["t_out"])))
        self._cash = after

    def summary(self):
        """Closed cash only. Open and pending activity is reported separately."""
        return dict(net=None if self._issue else round(self._cash - config.START_CAPITAL, 2),
                    fees=None if self._issue else round(sum(t["fees_rs"] for t in self.trades), 2),
                    trades=len(self.trades), wins=sum(t["net_rs"] > 0 for t in self.trades),
                    losses=sum(t["net_rs"] < 0 for t in self.trades),
                    open=self._open, pending=self._pending,
                    touch=sum(t[k] == truefill.TOUCH for t in self.trades for k in ("fill_in", "fill_out")),
                    unaffordable=self._unaffordable, issue=self._issue)
