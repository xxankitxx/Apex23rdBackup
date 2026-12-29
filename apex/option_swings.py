"""Intraday option swings for the isolated dashboard observer only.

Keep 45 pivot bars and 91 cumulative endpoints per near-week contract. Use the
same prominence rule as sidewatch_samples._pivots on a stream of sampled LTP,
exchange average and cumulative quantity. No subscription, order or file I/O.

23 Dec (docs 179/181, idea 1). A second, parallel day history per contract sits
beside the original 45-bar tracker, which is unchanged. The day history
  * keeps every completed one-minute candle of the session (no 45-minute cut),
  * ranks swings by prominence in typical one-minute ranges, never by age,
  * prices a swing AVWAP from exact exchange turnover when rounding cannot move
    it by a tick, otherwise from price x volume sums accumulated at each look,
  * accepts a look-to-look gap of at most GAP seconds inside a candle and marks
    anything longer as a hole (a hole is never filled, bridged or voted on),
  * raises a candle's high or low to a NEW exchange day high or low printed
    between two looks, the one intrasecond extreme the feed does reveal,
  * tests the owner's sequence on rolling completed minutes: fifteen for the
    opposing premium wholly under its previous-session line, then five for the
    bounce, then one for follow-through. Twenty-one minutes, never 35.

23 Dec, later (docs 183 C-04). The rolling test above is an EARLY INDICATION
only. The owner's own rule is read from clock-aligned chart candles on the
09:15 grid and is reported beside it, never merged with it:
  * `c15`  completed 15-minute chart candles (09:15, 09:30, ...) wholly under
           the previous-session line that lie inside the present unbroken run,
  * `c5`   a completed 5-minute chart candle (09:15, 09:20, ...) that is the
           bounce, with the next completed minute as follow-through.
The page pairs the two contracts and requires the 15-minute candle to have
CLOSED at or before the minute the 5-minute bounce candle began. Every candle
is built from one look a second (SEEN of 60 looks make a minute); the looks
each candle held are published so a sampled candle is never shown as exchange
OHLC.
"""
from collections import deque
import math
from .config import FO_BAR_CAPACITY
from statistics import median


def clock(minute):
    return "%02d:%02d" % divmod(555 + minute, 60)


GAP = 5        # seconds between two looks at one contract; the page-wide freshness bound
SEEN = 45      # looks a completed minute must hold, of 60
FLOOR = 2.0    # least swing importance, in typical one-minute ranges
KEEP = 1       # swings published per kind and contract: the most prominent high and low
BATCH = 10     # contracts re-ranked per update call, so a minute close never stalls a second
TICK = .05


def prominent(highs, lows, traded, open_left=False, floor=FLOOR):
    """Rank completed two-shoulder pivots by prominence. Age never enters.

    Lists are minute-indexed and None marks a hole. A pivot needs two completed
    bars on each side and trade in its own minute. Its dominance runs outward
    on each side until a more extreme bar, a hole or the edge of the record.
    Depth is the furthest opposite extreme inside that reach. Prominence is the
    smaller depth of the two sides: the right side always uses only what has
    already been observed, so a fresh wiggle ranks low until price has really
    left it. Only a left reach that arrives at the session's first minute is
    treated as open (no earlier higher ground can exist that day).
    """
    n = len(highs)
    ranges = [h-l for h, l in zip(highs, lows) if h is not None]
    if len(ranges) < 5:
        return []
    scale = max(.05, median(ranges))
    out = []
    for kind, a, b, sign in (("high", highs, lows, 1), ("low", lows, highs, -1)):
        for i in range(2, n-2):
            v = a[i]
            if v is None or not traded[i] or None in (a[i-2], a[i-1], a[i+1], a[i+2]):
                continue
            if min(sign*(v-a[j]) for j in (i-2, i-1, i+1, i+2)) <= 0:
                continue
            depth, reach = [], []
            for step in (-1, 1):
                j, far, count = i+step, 0., 0
                while 0 <= j < n and a[j] is not None and sign*(v-a[j]) > 0:
                    far = max(far, sign*(v-b[j]))
                    count += 1
                    j += step
                depth.append(far)
                reach.append(count)
            edge = open_left and reach[0] == i
            prominence = depth[1] if edge else min(depth)
            importance = prominence/scale
            if importance >= floor:
                out.append(dict(kind=kind, i=i, prominence=prominence, importance=importance,
                                reach=reach[0]+reach[1], broke=bool(edge or reach[0] >= 10)))
    out.sort(key=lambda p: (-p["importance"], -p["i"]))
    return out


class _Day:
    """Every completed minute of one exact contract, holes left as holes.

    Bar: (high, low, open, close, cumulative quantity, exchange turnover,
    sampled price x volume, looks, traded, quantity before the minute,
    gaps to the previous-session line (open, close, low, high) or None,
    gaps to today's own AVWAP (open, close, low, high)).
    """
    __slots__ = ("token", "qty", "turn", "pv", "at", "minute", "cur", "bars", "first", "breaks",
                 "why", "wicks", "top", "bottom", "prior", "since", "sig", "sig_at", "stage",
                 "stage_at", "dirty")

    def __init__(self, token):
        self.token = token
        self.qty = self.turn = self.pv = 0.
        self.at = self.minute = self.cur = self.first = self.why = None
        self.bars = {}
        self.breaks = self.wicks = self.since = 0
        self.top = self.bottom = self.prior = None
        self.sig = self.sig_at = self.stage = self.stage_at = None
        self.dirty = False

    def cut(self, why):
        """End continuity. The open minute is discarded, completed bars stay."""
        if self.at is not None:
            self.breaks += 1
            self.why = why
        self.cur = None
        self.at = None

    def observe(self, slot, px, avg, qty, prior, top=None, bottom=None):
        if self.at is not None and slot <= self.at:
            return
        minute, second = divmod(slot, 60)
        if self.at is not None and slot-self.at > GAP:
            self.cut("%d s without a look before %s:%02d" % (slot-self.at, clock(minute), second))
        fresh = self.at is None
        if prior != self.prior:
            # A changed previous-session line restarts the ordered tests only.
            self.prior = prior
            self.since = minute + (1 if second or self.cur is not None else 0)
        turnover = avg*qty
        line = (prior[0]*prior[1]+turnover)/(prior[1]+qty) if prior else None
        # Weighted equal prices can differ by a floating-point ulp. Equality
        # can never satisfy a strict under/over or a full-minute hold.
        if line is not None and abs(px-line) <= 1e-9:
            line = px
        hi = lo = px
        if not fresh:
            # A new exchange day extreme printed between two looks is a real
            # trade this sampler did not see. Nothing else inside a second is.
            if top and self.top and top > self.top and top > px:
                hi = top
            if bottom and self.bottom and bottom < self.bottom and bottom < px:
                lo = bottom
        self.top, self.bottom = top, bottom

        def widen(c, hi, lo):
            self.wicks += (hi > px and hi > c[2]) + (lo < px and lo < c[3])
            c[2] = max(c[2], hi)
            c[3] = min(c[3], lo)
            if line is not None and c[6] is not None:
                c[8] = min(c[8], lo-line)
                c[9] = max(c[9], hi-line)
            c[12] = min(c[12], lo-avg)
            c[13] = max(c[13], hi-avg)

        if minute != self.minute:
            if self.cur is not None:
                # Only the unseen extreme may belong to either side of the
                # boundary. This look's own price belongs to the new minute.
                if hi > px or lo < px:
                    old = self.cur
                    widen(old, hi if hi > px else old[2], lo if lo < px else old[3])
                self.close(self.minute)
            self.minute = minute
            if fresh and second:
                self.cur = None
            else:
                gp = px-line if line is not None else None
                gt = px-avg
                self.cur = [0, px, px, px, px, qty if fresh else self.qty, gp, gp, gp, gp, gt, gt, gt, gt]
        c = self.cur
        if c is not None:
            c[0] += 1
            c[4] = px
            widen(c, hi, lo)
            if line is not None and c[6] is not None:
                c[7] = px-line
            c[11] = px-avg
        if not fresh and qty > self.qty:
            self.pv += px*(qty-self.qty)
        self.qty, self.turn, self.at = qty, turnover, slot

    def close(self, m):
        c = self.cur
        self.cur = None
        if c[0] < SEEN:
            self.breaks += 1
            self.why = "%s held %d of 60 looks" % (clock(m), c[0])
            return
        self.bars[m] = (c[2], c[3], c[1], c[4], self.qty, self.turn, self.pv, c[0], self.qty > c[5], c[5],
                        None if c[6] is None else (c[6], c[7], c[8], c[9]), (c[10], c[11], c[12], c[13]))
        if self.first is None:
            self.first = m
        self.dirty = True
        self.stage, self.stage_at = self.stages(m+1), m+1

    def stages(self, end):
        """The ordered test on rolling completed minutes ending at `end`.

        run     completed minutes, counted back from now, whose whole sampled
                range stayed under the moving previous-session line
        chart   a clock-aligned 15-minute chart candle lies inside that run
        prev    the latest run of fifteen or more that has since ended, and why
        bounce  the latest five completed minutes in a row that began above a
                line, touched it and closed above it and higher; `follow` is
                the next completed minute holding above and closing higher;
                `held` says every later completed minute also stayed above;
                `grid` says the five are a clock-aligned 5-minute chart candle
        c15     up to two clock-aligned 15-minute chart candles, newest first,
                each [close time, looks held of 900, fewest looks in a minute],
                wholly under the line, traded in, and inside the present run
        c5      the same bounce test on clock-aligned 5-minute chart candles
                only, with `looks` (of 300) and `one`, the looks of the
                follow-through minute; False when none of them is a bounce
        """
        bars = self.bars
        span = 0
        while span < 60 and end-1-span >= self.since and end-1-span in bars:
            span += 1
        out = dict(at=clock(end), span=span)
        if not span:
            return out
        under = lambda m: m >= self.since and m in bars and bars[m][10] is not None and bars[m][10][3] < 0
        if self.prior is not None:
            run = 0
            while run < span and under(end-1-run):
                run += 1
            if run and not bars[end-1][4] > bars[end-run][9]:
                run, out["quiet"] = 0, True
            edge = end//15*15
            out.update(run=run, chart=bool(edge >= 15 and run >= end-edge+15))
            if run:
                out["since"] = clock(end-run)
            # Chart candles on the 09:15 grid. Every minute of the run is a
            # completed bar wholly under the line, so a grid candle inside the
            # run is a whole chart candle under it. No trade, no candle.
            c15, e = [], edge
            while e >= 15 and e-15 >= end-run and len(c15) < 2:
                if bars[e-1][4] > bars[e-15][9]:
                    looks = [bars[k][7] for k in range(e-15, e)]
                    c15.append([clock(e), sum(looks), min(looks)])
                e -= 15
            if c15:
                out["c15"] = c15
            m, limit = end-1-run, max(self.since, end-45)
            while m >= limit:
                while m >= limit and not under(m):
                    m -= 1
                if m < limit:
                    break
                last = m
                while under(m):
                    m -= 1
                if last-m >= 15:
                    out["prev"] = dict(len=last-m, to=clock(last+1),
                                       why="reclaimed" if last+1 in bars else "gap")
                    break
        found = None
        if span >= 5:
            def test(b, ref, idx):
                first, final = bars[b-5], bars[b-1]
                if first[idx] is None:
                    return None
                low = min(bars[m][idx][2] for m in range(b-5, b))
                if not (first[idx][0] > 0 >= low and final[idx][1] > 0 and final[3] > first[2]
                        and final[4] > first[9]):
                    return None
                if b == end:
                    return dict(t=clock(b), ref=ref, follow=None, held=True, grid=b % 5 == 0)
                nxt = bars[b]
                return dict(t=clock(b), ref=ref, follow=bool(nxt[8] and nxt[idx][2] > 0 and nxt[3] > final[3]),
                            held=all(bars[m][idx][2] > 0 for m in range(b+1, end)), grid=b % 5 == 0)
            def best(ends):
                found = failed = None
                for b in ends:
                    if b-5 < end-span:
                        break
                    for ref, idx in (("prior", 10), ("today", 11)):
                        r = test(b, ref, idx)
                        if r is None:
                            continue
                        if r["follow"] is not False and r["held"]:
                            # A confirmed bounce outranks a newer one still waiting.
                            if found is None or (found[0]["follow"] is None and r["follow"]):
                                found = (r, b)
                        elif failed is None:
                            failed = (r, b)
                    if found and found[0]["follow"]:
                        break
                return found or failed
            found = best(range(end, end-6, -1))
            found = found and found[0]
            # The same test on 5-minute chart candles of the 09:15 grid only.
            # Its follow-through minute is the next chart minute, whole too.
            chart = best([b for b in range(end, end-6, -1) if b % 5 == 0])
            if chart:
                r, b = chart
                out["c5"] = dict(t=r["t"], ref=r["ref"], follow=r["follow"], held=r["held"],
                                 looks=sum(bars[k][7] for k in range(b-5, b)),
                                 one=bars[b][7] if b < end else None)
                if r["follow"] is False:
                    idx = 10 if r["ref"] == "prior" else 11
                    out["miss1"] = ("no traded volume" if not bars[b][8] else
                                    "did not stay above" if bars[b][idx][2] <= 0 else "no higher close")
                # Both references can independently qualify on the SAME candle.
                # Which one the live premium still holds is only known to the
                # consumer. Never combine one line's bounce with another's hold.
                if r["follow"] and r["held"]:
                    ref, idx = ("today", 11) if r["ref"] == "prior" else ("prior", 10)
                    other = test(b, ref, idx)
                    if other and other["follow"] and other["held"]:
                        out["c5_alt"] = dict(out["c5"], ref=ref)
            elif span >= 6:
                out["c5"] = False
            # Keep the actual chart rejection separate from any rolling
            # attempt. This is computed once per closed minute, off-engine.
            end5 = end//5*5
            if end5-5 >= end-span and not chart:
                def rejection(idx):
                    first, last = bars[end5-5], bars[end5-1]
                    if first[idx] is None:
                        return "line missing"
                    if not last[4] > first[9]:
                        return "no traded volume"
                    if first[idx][0] <= 0:
                        return "opened on or below"
                    if all(bars[m][idx][2] > 0 for m in range(end5-5, end5)):
                        return "never touched"
                    if last[idx][1] <= 0:
                        return "no reclaim"
                    return "no higher close"
                out["miss5"] = [clock(end5), rejection(10), rejection(11)]
        out["bounce"] = found if found else (False if span >= 6 else None)
        return out

    def rank(self, end):
        """Significant swings and their AVWAPs through the last completed bar."""
        self.dirty = False
        self.sig, self.sig_at = [], end
        if self.first is None:
            return
        final = max(self.bars)
        self.sig_at = final + 1   # never give a recovered bar the restart time
        idx = range(self.first, final+1)
        get = self.bars.get
        rows = [get(m) for m in idx]
        found = prominent([r and r[0] for r in rows], [r and r[1] for r in rows],
                          [bool(r and r[8]) for r in rows], open_left=self.first == 0)
        last, count = self.bars[final], {"high": 0, "low": 0}
        for p in found:
            if count[p["kind"]] >= KEEP:
                continue
            m = self.first+p["i"]
            before = self.bars[m-1]
            qty, turnover = last[4]-before[4], last[5]-before[5]
            if not qty > 0:
                continue
            since = rows[p["i"]:]
            whole = None not in since
            # Two-decimal exchange averages bound each cumulative turnover to
            # half a paisa per unit; the difference carries both bounds.
            err = .005*(last[4]+before[4])/qty
            line, src = (turnover/qty if turnover > 0 and math.isfinite(turnover) else None), "exchange"
            if whole and line is not None and not min(r[1] for r in since) <= line <= max(r[0] for r in since):
                line = None
            if (line is None or err > TICK) and whole:
                line, src = (last[6]-before[6])/qty, "sampled"
            if line is None or not line > 0:
                continue
            row = dict(kind=p["kind"], t=clock(m), known=clock(m+3), line=round(line, 2), src=src,
                       rank=round(p["importance"], 2), prominence=round(p["prominence"], 2),
                       broke=p["broke"])
            if src == "exchange" and err > TICK:
                row["err"] = round(err, 2)
            count[p["kind"]] += 1
            self.sig.append(row)

    def closing(self):
        """Each published swing with its sum from the pivot minute to this
        look: (kind, pivot time, average, quantity, importance). Saved near the
        close so a later session can extend the same anchored average."""
        out = []
        for row in self.sig or ():
            hour, minute = map(int, row["t"].split(":"))
            m = hour*60+minute-555
            before = self.bars.get(m-1)
            if before is None:
                continue
            qty, turnover = self.qty-before[4], self.turn-before[5]
            if not qty > 0:
                continue
            value = turnover/qty if turnover > 0 and math.isfinite(turnover) else None
            if (value is None or .005*(self.qty+before[4])/qty > TICK) and self.cur is not None \
                    and all(k in self.bars for k in range(m, self.minute)):
                value = (self.pv-before[6])/qty
            if value is not None and value > 0:
                out.append([row["kind"], row["t"], round(value, 4), qty, row["rank"]])
        return out

    def cover(self, end):
        out = dict(bars=len(self.bars), breaks=self.breaks, wicks=self.wicks)
        if self.first is not None:
            out.update(first=clock(self.first), holes=max(0, end-self.first-len(self.bars)),
                       seen=self.bars[max(self.bars)][7])
        if self.why:
            out["why"] = self.why
        return out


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
            previous = [b[column] for b in rows[max(0,i-12):i-2] if b]
            broke = bool(previous) and all(sign*(value-x)>0 for x in previous)
            strength = (margin + move) / scale * (1 + min(2., vol[i]/typical)/4) / (1 + (n-i-3)/15)
            strength *= 1.25 if broke else 1.0
            if strength > rank:
                best, rank = i, strength
                extra = dict(rank=round(rank,3), broke=broke, prominence=round(margin,2),
                             departure=round(move,2))
        if best is None:
            continue
        # Subtract the close immediately BEFORE the pivot minute, including
        # the pivot's own trades in the anchored average.
        turnover = rows[-1][2] - rows[best-1][2]
        qty = rows[-1][3] - rows[best-1][3]
        if qty > 0 and turnover > 0 and math.isfinite(turnover):
            minute = end - n + best
            out.append(dict(kind=kind, t=clock(minute), known=clock(minute+3),
                            line=round(turnover / qty, 2), **extra))
    return out


class _Contract:
    __slots__ = ("token", "bars", "endpoints", "hi", "lo", "turnover", "qty", "reading",
                 "windows", "first", "last", "low_gap", "high_gap", "prior")

    def __init__(self, token):
        self.token = token
        self.bars = deque(maxlen=45)
        # A 90-minute futures search also needs the minute *before* the event.
        # Minute-indexed slots prevent a missing bar from shifting the baseline.
        self.endpoints = [None] * 91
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
                self.endpoints[(minute-1) % 91] = (minute-1, self.turnover, self.qty)
                self.reading = dict(minutes=sum(b is not None for b in self.bars), pivots=ranked(self.bars, minute))
                if self.reading["minutes"] != len(self.bars):
                    self.reading["span"] = len(self.bars)
                if self.prior and self.prior == prior:
                    self.windows.append((self.first,self.last,self.low_gap,self.high_gap,self.hi))
                    self.reading["timing"] = self.timing(minute)
                    self.reading["continuous"] = len(self.windows)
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
        self.restart()
        self.days = {}
        self.day_key = self.day_last = None

    def restart(self):
        """Original tracker only. Completed day bars survive."""
        self.last = self.session = None
        self.tracks = {}
        self.paused = {}

    def interrupt(self, why):
        """A feed interruption ends continuity for every contract. Completed
        minutes stay valid for the same token and volume series; the minutes
        lost become holes that no test may cross."""
        self.restart()
        for d in getattr(self, "days", {}).values():
            d.cut(why)

    def closing(self):
        """Swing sums of every contract looked at within GAP seconds."""
        out = {}
        for key, d in self.days.items():
            if d.at is not None and self.day_last-d.at <= GAP:
                rows = d.closing()
                if rows:
                    out[key] = rows
        return out

    def closed_minute(self, minute):
        """One unambiguous bar per contract for the observer's recovery journal.
        Never save an open candle, a clock test, a quote, or a decision."""
        return [[key, d.token, d.first, d.bars[minute][:10]] for key, d in self.days.items()
                if minute in d.bars and type(d.token) in (str, int) and d.token]

    def recover(self, expiry, generation, minute, records):
        """Restore completed bars only, before the first observation of this run.

        A missing minute is a hole. Never bridge timing tests or sampled
        turnover over an observer restart. A contract is invisible until a
        fresh row passes remember()'s normal token and cumulative volume checks.
        """
        if self.day_key is not None or not expiry or not 0 < minute < FO_BAR_CAPACITY:
            return
        days = {}
        for m, rows in records:
            if type(m) is not int or not 0 <= m < minute or not isinstance(rows, list):
                continue
            for row in rows:
                if not isinstance(row, list) or len(row) != 4:
                    continue
                key, token, first, bar = row
                if not (isinstance(key, str) and key.startswith(expiry+"|") and
                        type(token) in (str, int) and token and type(first) is int and 0 <= first <= m
                        and isinstance(bar, list) and len(bar) == 10):
                    continue
                hi, lo, op, close, q, turn, pv, seen, traded, before = bar
                if not (all(type(x) in (int, float) and 0 <= x <= 1e30
                            for x in (hi, lo, op, close, q, turn, pv, before)) and
                        0 < lo <= op <= hi and lo <= close <= hi and turn > 0 and q >= before > 0 and
                        type(seen) is int and SEEN <= seen <= 60 and traded is (q > before)):
                    continue
                d = days.get(key)
                # A reset volume series or registry replacement starts over,
                # even if the old token was reused later in the day.
                if not d or d.token != token or d.first != first:
                    d = days[key] = _Day(token)
                    d.first = first
                    d.minute, d.since = minute, minute+1
                    d.why, d.breaks = "observer restart; timing reset", 1
                if m in d.bars or before < d.qty or pv < d.pv:
                    continue
                d.bars[m] = (*bar, None, None)
                d.qty, d.turn, d.pv, d.dirty = q, turn, pv, True
        # If the first checkpoint was lost, do not infer an opening shoulder.
        for d in days.values():
            d.first = min(d.bars)
        self.days, self.day_key = days, (expiry, generation)

    def remember(self, slot, expiry, generation, samples, previous):
        if self.day_key is None or self.day_key[0] != expiry or (self.day_last is not None and slot < self.day_last):
            self.days = {}
        elif self.day_key[1] != generation:
            for d in self.days.values():
                d.cut("feed reconnected")
        self.day_key, self.day_last = (expiry, generation), slot
        prefix = expiry + "|"
        for key, sample in samples.items():
            token, px, avg, qty = sample[:4]
            if not key.startswith(prefix) or not all(math.isfinite(x) and x > 0 for x in (px, avg, qty)):
                continue
            d = self.days.get(key)
            if d is None or d.token != token or qty < d.qty:
                d = self.days[key] = _Day(token)
            d.observe(slot, px, avg, qty, previous.get(key) if previous else None, *sample[4:6])
        todo = BATCH
        for d in self.days.values():
            if d.dirty and d.at == slot:
                d.rank(slot//60)
                todo -= 1
                if not todo:
                    break

    def update(self, elapsed, expiry, generation, samples, previous=None, wide=None):
        """`samples` feed the original strict tracker. `wide` (default: the same
        rows) feeds the day history and may also hold a contract whose quote is
        fresh but whose last trade is older than five seconds: an untraded
        second is a flat second of a real candle, not an invented price."""
        if not expiry or elapsed < 0 or elapsed >= FO_BAR_CAPACITY * 60:
            if expiry or not 0 <= elapsed < FO_BAR_CAPACITY * 60:
                self.reset()
            else:
                # One read without a usable option row is an interruption,
                # not the end of the session's record.
                self.interrupt("no fresh option row in a read")
            return None
        slot = int(elapsed)
        session = (expiry, generation)
        # docs/186 D1: a small backward clock step is a repeated look, not a new session.
        if self.day_last is not None and self.day_key == session and 0 < self.day_last-slot <= GAP:
            return self.view(self.day_last//60)
        minute, second = divmod(slot, 60)
        if self.day_last != slot or self.day_key != session:
            self.remember(slot, expiry, generation, samples if wide is None else wide, previous)
        if self.session != session or self.last is None or slot < self.last:
            self.restart()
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
        for key, sample in samples.items():
            token, px, avg, qty = sample[:4]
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
                    if old.token == token and qty >= old.qty and 0 < minute-start < 91:
                        track.endpoints = old.endpoints
                        if minute-start < 45:
                            track.bars = old.bars
                            track.bars.extend([None] * (minute-start))
            prior = previous.get(key) if previous else None
            if second and prior != track.prior:
                track.windows.clear()
                track.prior = None
                track.reading.pop("timing",None)
                track.reading.pop("continuous",None)
            track.observe(minute, second, px, avg, qty, prior)
            live[key] = track
        for key, track in self.tracks.items():
            if key not in live and key not in samples:
                self.paused[key] = (last_minute, track)
        for key, (start, track) in list(self.paused.items()):
            sample = samples.get(key)
            if minute-start >= 91 or (sample and (sample[0] != track.token or not sample[3] >= track.qty)):
                del self.paused[key]
        self.tracks = live
        return self.view(minute)

    def common(self, end, pivots):
        """Premium AVWAP from the futures event, not an extra vote.
        Cumulative turnover and quantity just before the pivot are mandatory.
        """
        result = []
        for pivot in pivots:
            hour, minute = map(int, pivot["start"].split(":"))
            start = hour * 60 + minute - 555
            if not 0 <= start <= end-3:
                continue
            lines = {}
            for contract, track in self.tracks.items():
                if start < 1 or end-start > 90:
                    continue
                before = track.endpoints[(start-1) % 91]
                finish = track.endpoints[(end-1) % 91]
                if not before or not finish or before[0] != start-1 or finish[0] != end-1:
                    continue
                turnover, qty = finish[1]-before[1], finish[2]-before[2]
                if qty>0 and turnover>0 and math.isfinite(turnover):
                    lines[contract.split("|",1)[1]]=round(turnover/qty,2)
            result.append(dict(**pivot, lines=lines))
        return result

    def view(self, end):
        """`rows` is the original 45-bar reading, unchanged. `days` is the day
        history: only contracts looked at within GAP seconds are listed."""
        days = {}
        for key, d in self.days.items():
            if d.at is None or self.day_last-d.at > GAP:
                continue
            row = d.cover(end)
            if d.sig is not None:
                row.update(sig=d.sig, sig_at=clock(d.sig_at))
            if d.stage is not None and d.stage_at == end:
                row["stages"] = d.stage
            days[key.split("|", 1)[1]] = row
        return dict(through=clock(end), rows={key.split("|", 1)[1]: t.reading
                                              for key, t in self.tracks.items()}, days=days)
