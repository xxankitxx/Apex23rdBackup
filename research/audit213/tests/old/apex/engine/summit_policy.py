"""Selectable Summit policies. Every account owns its cash, order state and exits.

The reference account and its source books are left alone. Only the clock
accounts read edge_clock in place of apex_edge, under the same Summit slot.
"""
import math
from collections import deque

from .. import config
from . import paper, summit
from .conductor import AdaptiveConductor, exit_fill


class SpotClock:
    """Causal integer-second spot closes and rolling mean squared 60-second change.

    A price arriving after a boundary cannot revise that close. Missing closes
    break that pair. The last 1,800 seconds contain at most 1,741 pairs.
    """
    def __init__(self):
        self.samples = deque(maxlen=61)
        self.returns = deque()
        self.latest = None
        self.end = None
        self.total = 0.
        self.count = 0

    def observe(self, now, recv, price):
        second = int(now)
        if self.end is not None and now < self.end:
            return
        if self.end is not None and second - self.end > 1800:
            self.__init__()
        new = None
        if (price is not None and price > 0 and math.isfinite(price)
                and recv is not None and 0 < recv <= now):
            new = (recv, price)
        if self.end is None:
            self.end = second - 1
        for t in range(self.end + 1, second + 1):
            old = self.latest
            if new and new[0] <= t and (not old or new[0] >= old[0]):
                old = new
            px = old[1] if old and 0 <= t-old[0] <= config.SPOT_STALE_S else None
            self.samples.append(px)
            if len(self.samples) == 61:
                first = self.samples[0]
                value = (px-first)**2 if px is not None and first is not None else None
                self.returns.append(value)
                if value is not None:
                    self.total += value
                    self.count += 1
                if len(self.returns) > 1741:
                    gone = self.returns.popleft()
                    if gone is not None:
                        self.total -= gone
                        self.count -= 1
            self.end = t
        if new is None or self.latest is None or new[0] >= self.latest[0]:
            self.latest = new

    def value(self):
        if (len(self.returns) < 241 or self.count < .9*len(self.returns)
                or not self.samples or self.samples[-1] is None):
            return None
        return round(max(0., self.total/self.count), 3)


class Peers:
    """One-minute returns using only names fresh at both ends of the interval."""
    def __init__(self):
        self.rows = {}
        self.result = {}

    def update(self, engine, snap, now):
        sec = int(now)
        if sec in self.rows:
            return self.result

        def price(i, limit, mid=False):
            if i is None or not 0 <= now-float(snap["recv_ns"][i])*1e-9 <= limit:
                return None
            if mid:
                bid, ask = float(snap["bid"][i]), float(snap["ask"][i])
                return (bid+ask)/2 if 0 < bid <= ask and math.isfinite(ask) else None
            px = float(snap["ltp"][i])
            return px if px > 0 and math.isfinite(px) else None

        bank = price(engine.key.get("BANKNIFTY|FUT"), 5, True)
        fin = price(engine.key.get("FINNIFTY|SPOT"), 5)
        dm = getattr(engine, "domino", None)
        basket = {}
        if dm is not None:
            for i, w in zip(dm.eq_ids, dm.eq_w):
                if w > 0 and math.isfinite(w):
                    basket[int(i)] = (float(w), price(i, 5))
        before = self.rows.get(sec-60)
        self.rows[sec] = (bank, fin, basket)
        for t in list(self.rows):
            if t < sec-60:
                del self.rows[t]
        self.result = {}
        if before:
            b0, f0, start = before
            weights = sum(w for w, px in basket.values())
            pairs = [(w, px/start[i][1]-1) for i,(w,px) in basket.items()
                     if px and i in start and start[i][1]]
            valid = sum(w for w, ret in pairs)
            coverage = valid / weights if weights else 0.
            self.result = dict(bank=bank/b0-1 if bank and b0 else None,
                               fin=fin/f0-1 if fin and f0 else None,
                               basket=sum(w*r for w,r in pairs)/valid if coverage >= .7 else None,
                               coverage=coverage)
        return self.result


def supports(peers, direction):
    return sum(1 for k in ("bank", "fin", "basket")
               if peers.get(k) is not None and direction*peers[k] > 0) >= 2


def plan_for(position):
    # Only genuine impulse pullbacks share an exit plan. Expiry retests have
    # different setup metadata and retain the original owner's exits.
    if (position.get("src") in (summit.PULL, summit.FILL)
            and position.get("ep_type") == "SPOT-PULLBACK" and position.get("pb")):
        return "structure" if position.get("expiry") == position.get("plan_day") else "premium"
    return "source"


def liquid(ctx, opt, qty):
    from .summit_entry import visible_bid
    return visible_bid(ctx, opt, qty) is not None


class ManagedSummit(AdaptiveConductor):
    def __init__(self, day, book_order, name, features, **kw):
        if features not in config.SUMMIT_FEATURE_SETS:
            raise ValueError(features)
        super().__init__(day, book_order, "summit", name, **kw)
        self.features = frozenset(features.split("_"))
        if "entry" in self.features:
            self._entry_notes = {}
            self._entry_review = []
        if "clock" in self.features and "edge_clock" not in book_order:
            raise ValueError("missing edge_clock")
        if "pressure" in self.features and "summit_turn" not in book_order:
            raise ValueError("missing summit_turn")

    def describe(self):
        return super().describe() + ["Summit features " + ", ".join(sorted(self.features))]

    def step(self, cb, books, ctx):
        if "clock" in self.features:
            # Leave trigger priorities, source names, rule lookups and the crowd unchanged.
            books = books.copy()
            books[summit.PULL] = books["edge_clock"]
        return super().step(cb, books, ctx)

    def _entry_record(self, m, pe, cash, ctx, status):
        """One immutable trigger-time reading, including displaced opportunities."""
        from . import summit_entry as model
        book, key, t = m["book"], pe["key"], pe["t"]
        token = (book, key, t)
        if token in self._entry_notes:
            return self._entry_notes[token]
        try:
            if t != ctx["now_s"]:
                reading = dict(action="fallback", veto=False, why="original trigger unavailable")
            else:
                reading = model.decision(ctx, key, cash)
        except Exception as exc:
            reading = dict(action="error", veto=False, why=f"{type(exc).__name__}: {str(exc)[:100]}")
        self._entry_notes[token] = reading
        self._log(ctx, "entry_model", book=book, key=key, trigger=t, status=status,
                  capital=cash, why=reading["why"], reading=reading)
        if reading.get("units"):
            for seconds in (60, 180):
                self._entry_review.append((t, seconds, book, key, reading))
        return reading

    def _step(self, cb, books, ctx):
        if "entry" not in self.features:
            return super()._step(cb, books, ctx)
        now = ctx["now_s"]
        # These diagnostics never close a trade or alter the original reading.
        if self._entry_review:
            from .summit_entry import markout
            waiting = []
            for item in self._entry_review:
                t, seconds, book, key, reading = item
                if now < t+seconds:
                    waiting.append(item)
                    continue
                try:
                    result = markout(ctx, key, reading, t+seconds)
                except Exception as exc:
                    result = dict(issue=type(exc).__name__, due=t+seconds, measured_at=now, post_horizon=False)
                self._log(ctx, "entry_review", book=book, key=key, trigger=t, seconds=seconds, **result)
            self._entry_review = waiting
        cash = cb.capital
        fired = self._fired(books, now)
        result = super()._step(cb, books, ctx)
        for m, pe in fired:
            self._entry_record(m, pe, cash, ctx, "not evaluated by Summit")
        # A pending owner may be saved more recently than the warm checkpoint.
        # Preserve the trigger-time decision with the pending order itself.
        own = cb.ctl.get("owner")
        if own and "entry_model" not in own:
            note = self._entry_notes.get((own.get("book"), own.get("key"), own.get("t")))
            if note:
                own["entry_model"] = note
        return result

    def _check(self, m, pe, cb, books, ctx, reg):
        refused = super()._check(m, pe, cb, books, ctx, reg)
        if "entry" not in self.features:
            return refused
        reading = self._entry_record(m, pe, cb.capital, ctx, "blocked upstream" if refused else "eligible")
        if not refused and reading["veto"]:
            # A trigger can be checked again by a handover. Reuse its original
            # reading and record its veto only once. The refusal still applies.
            token = (m["book"], pe["key"], pe["t"])
            declined = self.__dict__.setdefault("_reported_declines", set())
            if token not in declined:
                declined.add(token)
                self._log(ctx, "entry_declined", book=m["book"], key=pe["key"], trigger=pe["t"], why=reading["why"])
            return "Summit entry: " + reading["why"]
        return refused

    def _open(self, cb, spos, ctx, own):
        p = super()._open(cb, spos, ctx, own)
        if p is not None:
            if "entry" in self.features:
                note = own.get("entry_model") if own.get("key") == p["key"] else None
                p["entry_model"] = note or self._entry_notes.get((own["book"], p["key"], own["t"])) or dict(
                    action="fallback", veto=False, why="trigger reading unavailable after restart")
            p["plan_day"] = self.day
            p["exit_plan"] = plan_for(p) if "plan" in self.features else "source"
            p["source_instance"] = ("edge_clock" if p["src"] == summit.PULL and "clock" in self.features
                                    else p["src"])
            self._log(ctx, "management", book=p["src"], key=p["key"], plan=p["exit_plan"],
                      instance=p["source_instance"], features=sorted(self.features))
        return p

    def _follow(self, cb, books, ctx):
        pos = cb.pos
        plan = pos.get("exit_plan", "source")
        if plan == "source":
            return super()._follow(cb, books, ctx)
        if ctx.get("risk_only"):
            return None  # base account's emergency risk exit still runs
        # Use paper's real quote checks, pending exit machinery and flattening.
        # Only the account position is stepped. The entry source keeps its own position.
        original = cb.p
        try:
            cb.p = config.VARIANTS[summit.FILL if plan=="structure" else summit.PULL]
            closed = paper.check_exit(cb, ctx)
        finally:
            cb.p = original
        if closed is not None:
            return self._record(cb, ctx, closed)

    def _record(self, cb, ctx, trade):
        # 23 Dec (docs/187): this row had no rule and none of the account's own fill figures, so a plan or pressure
        # exit could not be re-priced from the journal. From config.PAIR_FROM it carries them (a day before: unchanged).
        more = dict(rule=trade.get("rule"), **exit_fill(self.day, trade)) if config.pair_on(self.day) else {}
        self._log(ctx, "exit", book=trade["src"], key=trade["key"], exit=trade["exit"],
                  reason=trade["reason"], pnl_rs=trade["pnl_rs"], ret_pct=trade["ret_pct"],
                  capital=cb.capital, plan=trade.get("exit_plan"), **more)
        self.reason = f"flat after {trade['src']} {trade['reason']}"
        return ("exit", trade)

    def _own_exit(self, cb, books, ctx, held_by):
        base = super()._own_exit(cb, books, ctx, held_by)
        if base or "pressure" not in self.features or ctx.get("risk_only"):
            return base
        p = cb.pos
        if not p or p.get("pending") or p.get("unresolved") or (ctx.get("blackout") or {}).get("on"):
            return
        now = ctx["now_s"]
        o = (ctx.get("by_key") or {}).get(p["key"]) or {}
        from .summit_entry import fresh as current_quote
        fresh = bool(current_quote(o))
        signal = p.get("pressure_at")
        if signal is not None:
            if now-signal > 5:
                p.pop("pressure_at")
                p.pop("pressure_waiting", None)
                self._log(ctx, "pressure_expired", key=p["key"])
            elif fresh and now-o["age"] >= signal+1:
                from .summit_entry import visible_bid
                px = visible_bid(ctx, o, p["qty"], earliest=signal+1)
                if px is None:
                    if not p.get("pressure_waiting"):
                        self._log(ctx, "pressure_unfilled", key=p["key"], qty=p["qty"])
                        p["pressure_waiting"] = True
                    return
                p.pop("pressure_at")
                p.pop("pressure_waiting", None)
                p["exit_basis"] = "visible_bid_vwap"
                p["exit_trigger_t"] = signal + 1
                p["pressure_delay"] = round(now-signal, 4)
                t = paper.close_trade(cb, ctx, px, "SUMMIT opposing pressure", o)
                return self._record(cb, ctx, t)
            return
        turn = books["summit_turn"].pos
        if not turn or turn["t_in"] != now or turn["rr"] == p["rr"] or now <= p["t_in"]:
            return
        peers = ctx.get("summit_peers") or {}
        losing = bool(fresh and p.get("entry_ask") and o["bid"] < p["entry_ask"])
        agreed = supports(peers, -p["dir"])
        self._log(ctx, "opposing_turn", book=held_by, key=p["key"], signal=turn["key"],
                  losing=losing, bid=o.get("bid"), paid=p.get("entry_ask"), agreed=agreed, **peers)
        if losing and agreed:
            p["pressure_at"] = now
            p["pressure_peers"] = peers
