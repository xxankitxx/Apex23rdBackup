"""Intraday option swings for the isolated dashboard observer only.

Keep at most 45 minute summaries per subscribed near-week contract. Use the
same prominence rule as sidewatch_samples._pivots on a stream of sampled LTP,
exchange average and cumulative quantity. No subscription, order or file I/O.
"""
from collections import deque
import math
from statistics import median


def clock(minute):
    return "%02d:%02d" % divmod(555 + minute, 60)


def ranked(bars, end):
    """End counts completed minutes. Each bar is (high, low, turnover, quantity)."""
    if len(bars) < 5:
        return []
    rows = list(bars)
    n = len(rows)
    if rows[-1] is None:
        return []
    scale = max(.05, median(b[0]-b[1] for b in rows if b is not None))
    vol = [0] + [rows[i][3] - rows[i-1][3] if rows[i] and rows[i-1] else 0 for i in range(1, n)]
    typical = max(1., median(vol[1:]))
    out = []
    for kind, column, sign in (("high", 0, 1), ("low", 1, -1)):
        best, rank = None, 0.
        for i in range(2, n-2):
            if vol[i] <= 0 or None in rows[i-2:i+3]:
                continue
            value = rows[i][column]
            margin = min(sign * (value - rows[j][column]) for j in (i-2, i-1, i+1, i+2))
            if margin <= 0:
                continue
            move = max(sign * (value - rows[j][1-column]) for j in (i+1, i+2))
            strength = (margin + move) / scale * (1 + min(2., vol[i]/typical)/4) / (1 + (n-i-3)/15)
            if strength > rank:
                best, rank = i, strength
        if best is None:
            continue
        # Subtract the close immediately BEFORE the pivot minute, including
        # the pivot's own trades in the anchored average.
        turnover = rows[-1][2] - rows[best-1][2]
        qty = rows[-1][3] - rows[best-1][3]
        if qty > 0 and turnover > 0 and math.isfinite(turnover):
            minute = end - n + best
            out.append(dict(kind=kind, t=clock(minute), known=clock(minute+3),
                            line=round(turnover / qty, 2)))
    return out


class _Contract:
    __slots__ = ("token", "bars", "hi", "lo", "turnover", "qty", "reading",
                 "windows", "first", "last", "low_gap", "high_gap", "prior")

    def __init__(self, token):
        self.token = token
        self.bars = deque(maxlen=45)
        self.hi = self.lo = self.turnover = self.qty = 0.
        self.reading = {"minutes": 0, "pivots": []}
        self.windows = deque(maxlen=45)
        self.prior = None

    def timing(self, end):
        """Use only closed, clock-aligned bars. One minute summary preserves
        both sampled wick extremes relative to the moving D-1 line."""
        bars = list(self.windows)

        def span(finish, length):
            right = len(bars) + finish - end
            if finish < length or right < length or finish > end:
                return None
            chunk = bars[right-length:right]
            first = chunk[0][0]
            last = chunk[-1][1]
            if last[2] <= first[2]:
                return None
            return (first, last, min(b[2] for b in chunk), max(b[3] for b in chunk),
                    max(b[4] for b in chunk))

        def below(bar):
            return None if bar is None else bool(bar[3] < 0 and bar[4] < bar[1][3])

        five = (end-1)//5*5
        prior = (five-5)//15*15
        latest = end//15*15
        first = span(five,5)
        one = span(five+1,1)
        bounce = follow = None
        if first:
            start,close,low = first[:3]
            bounce = bool(start[1] > 0 >= low and close[1] > 0 and close[0] > start[0])
            if one:
                follow = bool(one[2] > 0 and one[1][0] > close[0])
        return dict(latest=below(span(latest,15)), prior=below(span(prior,15)),
                    bounce=bounce, follow=follow)

    def observe(self, minute, second, px, avg, qty, prior):
        if second == 0:
            if self.qty:
                self.bars.append((self.hi, self.lo, self.turnover, self.qty))
                self.reading = dict(minutes=sum(b is not None for b in self.bars), pivots=ranked(self.bars, minute))
                if self.reading["minutes"] != len(self.bars):
                    self.reading["span"] = len(self.bars)
                if self.prior and self.prior == prior:
                    self.windows.append((self.first,self.last,self.low_gap,self.high_gap,self.hi))
                    self.reading["timing"] = self.timing(minute)
                else:
                    self.windows.clear()
            self.prior = prior
            self.hi = self.lo = px
        else:
            self.hi = max(self.hi, px)
            self.lo = min(self.lo, px)
        self.qty, self.turnover = qty, avg * qty
        if self.prior:
            line = (prior[0]*prior[1] + self.turnover) / (prior[1]+qty)
            gap = px - line
            self.last = (px,gap,qty,line)
            if second == 0:
                self.first = self.last
                self.low_gap = self.high_gap = gap
            else:
                self.low_gap = min(self.low_gap,gap)
                self.high_gap = max(self.high_gap,gap)


class OptionSwings:
    """Accumulate each exact instrument independently, even as ATM moves.
    A missing, stale or torn row breaks only that instrument's continuity.
    """
    def __init__(self):
        self.reset()

    def reset(self):
        self.last = self.session = None
        self.tracks = {}
        self.paused = {}

    def update(self, elapsed, expiry, generation, samples, previous=None):
        if not expiry or elapsed < 0 or elapsed >= 390 * 60:
            self.reset()
            return None
        slot = int(elapsed)
        session = (expiry, generation)
        minute, second = divmod(slot, 60)
        if self.session != session or self.last is None or slot < self.last:
            self.reset()
        elif self.last == slot:
            return self.view(minute)
        last_minute = self.last // 60 if self.last is not None else minute
        if self.last is not None and slot > self.last + 1:
            for key, track in self.tracks.items():
                self.paused[key] = (last_minute, track)
            self.tracks.clear()
        self.session, self.last = session, slot
        live = {}
        prefix = expiry + "|"
        for key, (token, px, avg, qty) in samples.items():
            if not key.startswith(prefix) or not all(math.isfinite(x) and x > 0 for x in (px, avg, qty)):
                continue
            track = self.tracks.get(key)
            if track is None or track.token != token or qty < track.qty:
                # Never certify a partial opening minute or a reset volume series.
                if second:
                    continue
                track = _Contract(token)
                # Keep previously completed bars only for the same volume series.
                # Mark every interrupted minute as a hole. Never infer a candle,
                # a shoulder, a wick or a timing confirmation through that hole.
                saved = self.paused.pop(key, None)
                if saved:
                    start, old = saved
                    if old.token == token and qty >= old.qty and 0 < minute-start < 45:
                        track.bars = old.bars
                        track.bars.extend([None] * (minute-start))
            prior = previous.get(key) if previous else None
            if second and prior != track.prior:
                track.windows.clear()
                track.prior = None
                track.reading.pop("timing",None)
            track.observe(minute, second, px, avg, qty, prior)
            live[key] = track
        for key, track in self.tracks.items():
            if key not in live and key not in samples:
                self.paused[key] = (last_minute, track)
        for key, (start, track) in list(self.paused.items()):
            sample = samples.get(key)
            if minute-start >= 45 or (sample and (sample[0] != track.token or not sample[3] >= track.qty)):
                del self.paused[key]
        self.tracks = live
        return self.view(minute)

    def view(self, end):
        return dict(through=clock(end), rows={key.split("|", 1)[1]: t.reading
                                              for key, t in self.tracks.items()})
