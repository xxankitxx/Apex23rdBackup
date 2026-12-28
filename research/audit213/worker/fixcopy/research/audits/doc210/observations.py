"""Entry evidence for the 24 frozen Doc 209 profiles. No lookups in trade results."""

from collections import OrderedDict
from dataclasses import dataclass
import math
from numbers import Integral, Real

from .rules import PROFILES, decide


SECOND = 1_000_000_000
WINDOW = 60 * SECOND
MAX_FRAMES = 650  # 601 at the native 100 ms cadence, including both endpoints


def _stamp(now_s):
    # Match the millisecond clock used by the original shadow_policies._ns.
    return round(now_s * 1000) * 1_000_000


def _fresh(received, stamp):
    return (isinstance(received, Integral) and not isinstance(received, bool)
            and received > 0 and 0 <= stamp - int(received) <= 5 * SECOND)


def _index(i, size):
    return isinstance(i, Integral) and not isinstance(i, bool) and 0 <= i < size


def _price(x):
    if isinstance(x, Real) and not isinstance(x, bool) and 0 < x < math.inf:
        return float(x)


@dataclass(frozen=True, slots=True)
class _Frame:
    future: float | None
    receipts: object
    bid: object
    ask: object

    def quote(self, i, stamp):
        if not _index(i, len(self.receipts)) or not _fresh(self.receipts[i], stamp):
            return None
        bid, ask = _price(self.bid[i]), _price(self.ask[i])
        return (bid, ask) if bid and ask and bid <= ask else None


class Evidence:
    """Exact engine snapshots. A hole cannot be filled by a later observation."""

    _retention = WINDOW

    def __init__(self):
        self.frames = OrderedDict()
        self.identity = self.latest = None
        self.keys = {}
        self.events = []

    def _observed_at(self, ctx):
        return _stamp(ctx["now_s"])

    def _current(self, now_s):
        return self.latest == _stamp(now_s)

    def _samples(self, times):
        return [self.frames.get(t) for t in times], {}

    def observe(self, engine, ctx):
        now = self._observed_at(ctx)
        # Engine.load_registry replaces the key map as a unit. Keep the row map
        # only for the current epoch. A registry reset may recycle a row number.
        identity = (engine.day, engine.reg_version, engine.fut_id)
        # The simulator can expose one feed instant to multiple engine polls.
        # Replace only that instant. A backwards clock does start a new history.
        gap = self.latest is not None and not 0 <= now - self.latest <= 5 * SECOND
        if identity != self.identity or gap:
            self.frames.clear()
            self.identity, self.keys = identity, dict(engine.key)
        self.latest = now
        snap = ctx.get("entry_snap")
        if ctx.get("risk_only") or (ctx.get("blackout") or {}).get("on") or snap is None:
            self.frames.clear()
            return
        fid = engine.fut_id
        received = snap["recv_ns"]
        future = None
        # entry_snap is the original Table snapshot in Engine.step. Market.push
        # puts the midpoint in a separate copy. Never fall back to the spot row.
        if (_index(fid, len(received)) and self.keys.get("NIFTY|FUT") == fid
                and _fresh(received[fid], now)):
            future = _price(snap["ltp"][fid])
        self.frames[now] = _Frame(future, received.copy(), snap["bid"].copy(), snap["ask"].copy())
        while len(self.frames) > MAX_FRAMES or next(iter(self.frames)) < now - self._retention:
            self.frames.popitem(last=False)

    def veto(self, book, source, now_s, key, right, signal=None, fire_id=None):
        rule = PROFILES[book]
        side = 0
        if (isinstance(key, str) and key.startswith("NIFTY|OPT|")
                and right in ("CE", "PE") and key.endswith("|" + right)):
            side = 1 if right == "CE" else -1
        signal = signal if isinstance(signal, dict) else {}
        state, direction = signal.get("regime"), signal.get("regime_dir")
        prices = quotes = None
        details = {}
        if rule != "trend_conflict" and self._current(now_s):
            now = self.latest
            times = (now - WINDOW, now - 30 * SECOND, now)
            frames, details = self._samples(times)
            prices = tuple(f.future if f else None for f in frames)
            if rule == "unconfirmed_recovery" and side:
                i = self.keys.get(key)
                quotes = tuple(f.quote(i, t) if f else None for f, t in zip(frames, times))
        decision = decide(rule, side, prices, quotes, state, direction)
        self.events.append(dict(book=book, source=source, trigger=now_s, key=key, right=right,
                                rule=rule, decision=decision, futures=prices, quotes=quotes,
                                regime=state, regime_dir=direction, fire_id=fire_id, **details))
        return decision == "veto"
