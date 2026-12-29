"""Retrospective score and S/R diagnostics from completed observer journals only.

No order book reconstruction, simulated trades or future-dependent sampling of
signs. Compare per-unit marks on the same option. Track size changes separately.
The endpoint is the first publication at or after the deadline. A missing price
there stays missing. This is descriptive quote movement, not a return on capital.
"""
from collections import Counter, defaultdict, deque
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
import hashlib
from itertools import combinations
import json
from pathlib import Path
from statistics import fmean

from .evolution_evidence import FACTORS, IST, _number, _rows

# session_evidence.cjs schema 185 serializes the unnamed contribution array
# in the owner order in insight-model.js. Reject unknown budgets/schemas.
_KEYS = ("anchor", "stocks", "flow", "position", "structure", "sellers", "combined")
_BUDGETS = (15, 20, 30, 12, 15, 8)
_HORIZONS = (300, 900)
_TOLERANCE = 3.0
_CUT = 5.0
_SEPARATION = 300
_PAIRS = tuple(combinations(range(7), 2))


def _leg(k, q):
    return (isinstance(k, str) and len(k) <= 16 and k.endswith(("|CE", "|PE"))
            and k[:-3].isascii() and k[:-3].isdigit() and 0 < int(k[:-3]) < 1000000
            and type(q) is int and 0 < q < 10000000)


def _quotes(x):
    """prices[3] is a full-unit bid from priceCandidate. [4] is score, never price."""
    rows = x.get("prices")
    if not isinstance(rows, list) or len(rows) > 32:
        raise ValueError
    quotes = {}
    seen = set()
    for row in rows:
        if not isinstance(row, list) or len(row) < 4:
            raise ValueError
        k, q, _, bid = row[:4]
        if k in seen:
            raise ValueError
        seen.add(k)
        if _leg(k, q) and _number(bid) and .001 <= bid < 1000000:
            quotes[k] = q, bid
    if x.get("trade") and quotes:
        if len(rows) != 1:
            raise ValueError("Held quote must name a single option")
        # In schema 185 some older sessions have no separate quote clocks.
        # When present, check the publication clock against the recorded
        # whole-position bid. This is still not a market fill at receipt.
        marked = x.get("heldExit")
        if marked is not None:
            t = x["at"]
            if ((marked["units"], marked["bidSweep"]) != quotes.get(marked["contract"])
                    or not _number(marked["validUntil"]) or t > marked["validUntil"]
                    or not _number(x["trade"][1]) or any(
                        not _number(marked[key]) or not x["trade"][1] <= marked[key] <= t
                        or t - marked[key] > 3 for key in ("quoteAt", "depthAt"))):
                quotes.clear()
    return quotes


def _signals(x):
    """Check alignment against the six budgets before attaching names to anonymous rows."""
    strike, side, qty = x["contract"]
    k = f"{strike}|{side}"
    if type(strike) is not int or not _leg(k, qty):
        raise ValueError
    net, coverage, combined, _, essential, _ = x["reading"]
    detail = x["detail"]
    if len(detail) != 6 or not _number(net) or not _number(coverage):
        raise ValueError
    points = []
    covered = 0.
    for budget, (weight, quality, raw, value, *_) in zip(_BUDGETS, detail):
        if weight != budget or not _number(quality) or not 0 <= quality <= 1:
            raise ValueError
        if quality:
            if (not _number(raw) or abs(raw) > 100 or not _number(value)
                    or abs(weight * quality * raw / 100 - value) > 1e-8):
                raise ValueError
        elif value is not None:
            raise ValueError
        covered += weight * quality
        points.append(value)
    if abs(sum(p or 0 for p in points) - net) > 1e-7 or abs(covered - coverage) > 1e-7:
        raise ValueError
    if combined is not None and (not _number(combined) or essential is not True or
                                 coverage < 75 or points[2] is None or abs(net - combined) > 1e-7):
        raise ValueError
    points.append(combined)
    signs = tuple(None if p is None else 1 if p > 0 else -1 if p < 0 else 0 for p in points)
    return k, qty, signs


def _sr(x, start):
    """Mirror the S/R rank clock and PUT orientation on saved primary samples only."""
    at = x["at"]
    quality, value = x["detail"][4][1:3]
    if not (start + 33300 < at < start + 54000 and quality >= .20):
        return None
    strike, side, qty = x["contract"]
    signed = value if side == "CE" else -value
    score = float(Decimal(float(signed)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP))
    if not score:
        return None
    clock = datetime.fromtimestamp(at, IST).strftime("%H:%M:%S.%f")[:-3]
    market = x.get("srMarket")
    spot, fut = market if isinstance(market, list) and len(market) == 2 else (None, None)
    points = float(Decimal(float(x["detail"][4][3]) * (1 if side == "CE" else -1))
                   .quantize(Decimal(".01"), rounding=ROUND_HALF_UP))
    return dict(at=at, time=clock, score=score, points=points, coverage=round(quality, 4),
                spot=spot if _number(spot) and spot>0 else None, fut=fut if _number(fut) and fut>0 else None,
                strike=strike, right=side, units=qty, bid_change_pct={}, followup={})


def _ranks(samples):
    """Retrospective ranks, never a signal. Preserve the raw top five independently."""
    result = {}
    for label, side in (("high", 1), ("low", -1)):
        ordered = sorted((s for s in samples if s["score"] * side > 0),
                         key=lambda s: -side * s["score"])
        raw, separated = [], []
        for s in ordered:
            if len(raw) < 5 and all(s["score"] != p["score"] for p in raw):
                raw.append(s)
            if len(separated) < 5 and all(abs(s["at"] - p["at"]) >= _SEPARATION for p in separated):
                separated.append(s)
            if len(raw) == len(separated) == 5:
                break
        weighted = []
        for p in sorted(ordered, key=lambda x: (-side*x["points"],x["at"])):
            if p["points"] and all(p["points"] != q["points"] for q in weighted):
                weighted.append(p)
                if len(weighted) == 5:
                    break
        result[label] = dict(readings=len(ordered), raw=raw, spaced=separated, weighted=weighted)
    return result


def _summarize(tally):
    summary = {}
    for i, name in enumerate(_KEYS):
        summary[name] = {}
        for side, sign in (("for", 1), ("against", -1), ("neutral", 0)):
            n, higher, total = tally.get((i, sign), (0, 0, 0.))
            summary[name][side] = dict(n=n, higher=higher, mean_pct=round(total / n, 5) if n else None)
    return summary


class _Horizon:
    def __init__(self, seconds):
        self.seconds = seconds
        self.label = f"{seconds // 60}m"
        self.waiting = deque()
        self.losses = Counter()
        self.counts = Counter()
        self.ready = {}
        self.epoch = 0
        self.bounds = {}
        self.groups = {name: defaultdict(lambda: [0, 0, 0.])
                       for name in ("all", "flat", "held", "spaced", "flat_CE", "flat_PE")}

    def cut(self, cause):
        for pending in self.waiting:
            if pending[-1] is not None:
                pending[-1]["followup"][self.label] = cause
        self.losses[cause] += len(self.waiting)
        self.waiting.clear()

    def observe(self, at, contract, qty, bid, signs, context, sr):
        # Select a second, time-thinned set using information at the start.
        # Even a subsequent unmatched observation consumes this side's slot.
        side = contract[-2:]
        spaced = at >= self.ready.get(side, 0)
        target = at + self.seconds
        if spaced:
            self.ready[side] = target + _TOLERANCE
            self.counts["spaced_starts"] += 1
        self.waiting.append((target, contract, qty, bid, signs, context, spaced, self.epoch, sr))
        if len(self.waiting) > 8000:
            raise ValueError("Observer publication rate above journal format")

    def resolve(self, at, quotes, unavailable=None):
        while self.waiting and self.waiting[0][0] <= at:
            target, key, qty, bid, signs, context, spaced, epoch, sr = self.waiting.popleft()
            reason = ("outside_tolerance" if at-target > _TOLERANCE else
                      unavailable or ("missing_later_bid" if key not in quotes else None))
            if reason:
                self.losses[reason] += 1
                if sr is not None:
                    sr["followup"][self.label] = reason
                continue
            units, later = quotes[key]
            move = 100 * (later / bid - 1)
            key_size = "size_changed" if qty != units else "same_size"
            self.counts[key_size] += 1
            self.counts["across_break"] += int(epoch != self.epoch)
            bounds = self.bounds.setdefault(key_size, [move, move])
            bounds[0], bounds[1] = min(bounds[0], move), max(bounds[1], move)
            if sr is not None:
                sr["bid_change_pct"][self.label] = round(move, 5)
                sr["followup"][self.label] = key_size
            groups = ("all", context, "spaced") if spaced else ("all", context)
            if context == "flat":
                groups += ("flat_" + key[-2:],)
            for name in groups:
                self.counts[name] += 1
                for i, sign in enumerate(signs):
                    if sign is None:
                        continue
                    row = self.groups[name][i, sign]
                    row[0] += 1
                    row[1] += int(move > 0)
                    row[2] += move

    def result(self):
        self.cut("end_of_record")
        return dict(matched=self.counts["all"], flat=self.counts["flat"], held=self.counts["held"],
                    same_size=self.counts["same_size"], size_changed=self.counts["size_changed"],
                    across_break=self.counts["across_break"], move_bounds_pct=self.bounds,
                    spaced=self.counts["spaced"], spaced_starts=self.counts["spaced_starts"],
                    missing=dict(self.losses), scores={k: _summarize(g) for k, g in self.groups.items()})


def _audit(rows, day):
    start = datetime.fromisoformat(day).replace(tzinfo=IST).timestamp()
    earliest = start + 33300
    windows = [_Horizon(h) for h in _HORIZONS]
    stats, answered = Counter(), Counter()
    agreement = {(i, j): [0, 0] for i, j in _PAIRS}
    ranks = []
    version = previous = previous_expiry = None
    last_at = 0
    for x in rows:
        stats["publications"] += 1
        at, received = x["at"], x["received"]
        if (x["day"] != day or not _number(at) or not start <= at < start + 86400 or at <= last_at
                or not _number(received) or x["evidenceSchema"] != 185):
            raise ValueError
        last_at = at
        expiry = x["w0"]
        if date.fromisoformat(expiry).isoformat() != expiry or expiry < day:
            raise ValueError
        clock = x.get("quoteClock")
        # Preserve the historical build as an isolated legacy identity rather
        # than silently combining recordings with unknown scoring code.
        scoring = x.get("scoreBuild") if "scoreBuild" in x else x.get("gatewayBuild")
        schema = (x.get("gradeVersion"), scoring, x.get("rules"), clock is not None)
        if schema[0] is not None and (type(schema[0]) is not int or not 0 < schema[0] < 10000):
            raise ValueError
        if version is not None and schema != version:
            raise ValueError("Mixed score versions")
        version = schema
        if previous_expiry and previous_expiry != expiry:
            for window in windows:
                window.cut("expiry_change")
        previous_expiry = expiry
        end = start + (55800 if expiry == day else 56700)
        if (not earliest <= at < end or x.get("halted") is not False or x.get("pause")
                or not 0 <= received - at <= _TOLERANCE
                or clock is not None and (clock["feed"] != "LIVE" or clock["guard"] is not False)):
            stats["paused_or_stale"] += 1
            for window in windows:
                window.epoch += 1
                # The first publication at the deadline is binding, even
                # when stale. An earlier gap need not erase a valid endpoint.
                window.resolve(at, {}, "invalid_endpoint")
            previous = None
            continue
        worker, sequence = x["worker"], x["sequence"]
        if not isinstance(worker, str) or not worker or type(sequence) is not int:
            raise ValueError
        if previous:
            old_at, old_received, old_worker, old_expiry, old_sequence = previous
            if received < old_received:
                raise ValueError("Out of order publication")
            if (worker != old_worker or expiry != old_expiry or at - old_at > _CUT
                    or sequence <= old_sequence):
                stats["breaks"] += 1
                for window in windows:
                    window.epoch += 1
        previous = (at, received, worker, expiry, sequence)
        quotes = _quotes(x)
        context = "held" if x.get("trade") else "flat"
        primary = _signals(x)
        if context == "held" and (x["trade"][0] != f"NIFTY|OPT|{expiry}|{primary[0]}" or x.get("other")):
            raise ValueError("Wrong held contract")
        for window in windows:
            window.resolve(at, quotes)
        references = [primary]
        if x.get("other"):
            other = _signals(x["other"])
            if primary[0][-2:] == other[0][-2:]:
                raise ValueError("Duplicate reference")
            references.append(other)
        for index, (contract, qty, signs) in enumerate(references):
            stats["references"] += 1
            stats[context] += 1
            sr = _sr(x, start) if not index else None
            if sr is not None:
                ranks.append(sr)
            for i, s in enumerate(signs):
                if s is not None:
                    answered[_KEYS[i]] += 1
            for (i, j), count in agreement.items():
                if signs[i] and signs[j]:
                    count[0] += 1
                    count[1] += int(signs[i] == signs[j])
            mark = quotes.get(contract)
            if not mark or mark[0] != qty:
                stats["no_initial_bid"] += 1
                if sr is not None:
                    sr["followup"] = {"5m":"no_initial_bid","15m":"no_initial_bid"}
                continue
            stats["priced"] += 1
            for window in windows:
                window.observe(at, contract, qty, mark[1], signs, context, sr)
    if not version:
        raise ValueError
    # A legacy journal can describe its own day, but cannot be pooled as
    # version-compatible simply because the missing identifiers coincide.
    grade, build, rules, clocks = version
    version_id = None
    if (grade and clocks and isinstance(build, str) and len(build) in (8,24)
            and all(c in '0123456789abcdef' for c in build)
            and isinstance(rules, dict) and type(rules.get("v")) is int
            and isinstance(rules.get("sw"), list)):
        blob = json.dumps(["bid-endpoints-v2",version], sort_keys=True, allow_nan=False).encode()
        version_id = hashlib.sha256(blob).hexdigest()
    return dict(day=day, grade_version=grade, quote_clock=clocks, version=version_id,
                counts=dict(stats), answered=dict(answered),
                horizons={w.label: w.result() for w in windows},
                overlap=[dict(first=_KEYS[i], second=_KEYS[j], signed=n, same=same)
                         for (i, j), (n, same) in agreement.items()], sr=_ranks(ranks))


def _metrics(d):
    stats = Counter(d["counts"])
    first, last = (d["horizons"][h] for h in ("5m", "15m"))
    metrics = []
    def metric(label, value, note):
        metrics.append(dict(label=label, value=value, note=note))
    metric("Same option · per-unit bid changes", f"5 min · {first['matched']:,}   15 min · {last['matched']:,}",
           f"{stats['priced']:,}/{stats['references']:,} primary and opposite readings had sized bids. "
           "First publication at or within 3 s after the horizon. Quantity and depth mix can change. No fill or net profit implied.")
    metric("Same option · size and continuity", f"Size changed · {first['size_changed']:,} / {last['size_changed']:,}",
           f"5 / 15 min across recording gaps · {first['across_break']:,} / {last['across_break']:,}. Both endpoints valid. Path unknown.")
    metric("Matched while flat / held", f"5 min · {first['flat']:,} / {first['held']:,}   15 min · {last['flat']:,} / {last['held']:,}",
           f"Spaced by horizon per side · {first['spaced']} and {last['spaced']} matched. "
           "Opposite signs can mirror each other. Flat quote timestamps are unavailable.")
    def show(v):
        return f"{v['mean_pct']:+.2f}% ({v['n']:,})" if v["n"] else "—"

    def summary(h, key):
        def pair(pop):
            g = h["scores"][pop][key]
            return f"{show(g['for'])} / {show(g['against'])}"
        return "Call " + pair("flat_CE") + " · Put " + pair("flat_PE")

    for key in _KEYS:
        metric(f"{FACTORS[key]} · while flat", "5 min · " + summary(first, key),
               "15 min · " + summary(last, key) + ". For / against, mean bid change (count). Neutral omitted.")
    for h, minutes in ((first, 5),(last, 15)):
        g = h["scores"]["spaced"]["combined"]
        metric(f"Spaced combined readings · {minutes} min", f"For {show(g['for'])} · Against {show(g['against'])}",
               "One start per side per horizon plus 3 s. Missing outcomes consume their slots. Includes flat and held.")
    pairs = [p for p in d["overlap"] if "combined" not in (p["first"], p["second"]) and p["signed"]]
    if pairs:
        top = max(pairs, key=lambda p: p["signed"])
        metric("Most frequently co-observed signs", FACTORS[top["first"]] + " / " + FACTORS[top["second"]],
               f"Same direction on {top['same']:,}/{top['signed']:,} signed readings across flat and held. "
               "Agreement does not establish separate predictive value.")
    def marks(which):
        return ", ".join(f"{p['score']:+.2f} at {p['time'][:8]}" for p in d["sr"][which]["spaced"]) or "unavailable"
    metric("S/R · separate observations", "Highs · " + marks("high"),
           "Lows · " + marks("low") + ". Strongest saved primary readings at least 5 min apart per sign. "
           "Retrospective, 09:15–15:00 IST, ≥20% coverage.")
    return metrics


def _final_ranks(path, day, sampled):
    """The observer can see more than one publication per journal second. Preserve its own winners."""
    if not path.is_file() or path.stat().st_size > 4*1024*1024:
        return None
    pack = json.loads(path.read_bytes())
    x = pack.get("srHistory") or {}
    if (pack.get("day") != day or x.get("day") != day or x.get("v") != 3 or x.get("mode") != "live"
            or "supportPoints" not in x or "resistancePoints" not in x):
        return None
    start = datetime.fromisoformat(day+"T00:00:00+05:30").timestamp()
    if not (start+54000 <= pack["at"] < start+86400 and start+54000 <= x["last"] <= pack["at"]):
        return None
    out = {}
    for side, key, sign in (("high","support",1),("low","resistance",-1)):
        group = out[side] = {}
        for source, name in ((key,"raw"),(key+"Points","weighted")):
            rows = x[source]
            if not isinstance(rows,list) or len(rows)>5:
                raise ValueError
            rank, prior = [],float("inf")
            for p in rows:
                at, val, quality, pts = (p[k] for k in ("at","value","quality","points"))
                if (not all(_number(v) for v in (at,val,quality,pts)) or not start+33300<at<start+54000
                        or not .2<=quality<=1 or abs(val)>100 or abs(pts-.15*val*quality)>1e-8):
                    raise ValueError
                score, points = [float(Decimal(float(v)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)) for v in (val,pts)]
                level = sign*(points if name=="weighted" else score)
                if not 0<level<prior:
                    raise ValueError
                prior = level
                # Do not invent a follow-up for an intra-second winner missing from the journal.
                observed = next((r for r in sampled[side][name] if r["at"]==at and
                                 r["score"]==score and r["points"]==points), {})
                row = dict(observed, at=at,time=datetime.fromtimestamp(at, IST).strftime("%H:%M:%S.%f")[:-3],
                           score=score,points=points,coverage=round(quality,4))
                for k in ("spot","fut"):
                    row[k] = p.get(k) if _number(p.get(k)) and p[k]>0 else None
                rank.append(row)
            group[name] = rank
    return out


def analyze(data_dir, day):
    """Call only after close. Bad or missing inputs never block the ordinary ledger."""
    unavailable = dict(detail={}, metrics=[])
    try:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError
        path = Path(data_dir) / "evidence" / (day + ".jsonl")
        d = _audit(_rows(path, limit=320, maximum=90000), day)
        issues = []
        if not d["version"]:
            issues.append("Observer clocks or version details incomplete. This day is excluded from score trends.")
        if not d["counts"].get("priced"):
            issues.append("No sized bids at saved score readings. Later moves unavailable.")
        try:
            actual = _final_ranks(path.with_name("current.json"), day, d["sr"])
            if actual:
                d["observer_sr"] = actual
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
            issues.append("Unverified observer S/R ranks. Showing the dated journal sample only.")
        return dict(detail=d, metrics=_metrics(d), issues=issues)
    except FileNotFoundError:
        return dict(unavailable, issues=["No saved observer journal for later bid comparisons."])
    except (OSError, KeyError, IndexError, AttributeError, TypeError, ValueError, ArithmeticError, RecursionError):
        return dict(unavailable, issues=["Later bid comparisons withheld. Check the observer journal, chronology and score version."])


def compact(detail):
    """Daily flat-only bid differences for equal-day summaries in the verified archive."""
    if not detail or not detail.get("version"):
        return {}
    changes = {}
    for horizon, group in detail["horizons"].items():
        changes[horizon] = {}
        for name in _KEYS:
            # Compare CE with CE, PE with PE. A sign represented only on
            # the opposite side is not a within-side comparison.
            paired = []
            for side in ("flat_CE", "flat_PE"):
                scores = group["scores"][side][name]
                if scores["for"]["n"] and scores["against"]["n"]:
                    paired.append(scores["for"]["mean_pct"] - scores["against"]["mean_pct"])
            if paired:
                changes[horizon][name] = round(fmean(paired), 5)
    return dict(schema=1, version=detail["version"], delta_pp=changes)


def history(reviews):
    """Show a descriptive multi-day difference. No inference from overlapping seconds."""
    if not reviews:
        return []
    today = reviews[-1].get("observations") or {}
    if not isinstance(today, dict) or today.get("schema") != 1 or not today.get("version"):
        return []
    seen, values = set(), defaultdict(list)
    for review in reviews[-100:]:
        day = review.get("day")
        record = review.get("observations")
        if (not isinstance(record, dict) or not isinstance(day, str)
                or day in seen or day > reviews[-1]["day"] or record.get("schema") != 1
                or record.get("version") != today["version"]):
            continue
        seen.add(day)
        changes = record.get("delta_pp")
        if not isinstance(changes, dict):
            continue
        for horizon in ("5m", "15m"):
            row = changes.get(horizon)
            if not isinstance(row, dict):
                continue
            for key in _KEYS:
                if _number(row.get(key)):
                    values[horizon, key].append(row[key])
    out = [dict(label="Comparable score history · up to 100 reviews",
                value=f"Matching sessions · {len(seen)}",
                note="Same build and score versions only. While flat, compare both signs within calls or within puts. "
                     "Equal weight per available side, then per day. Repeated readings overlap. Descriptive only.")]

    def fmt(horizon, name):
        group = values[horizon, name]
        if len(group) < 2:
            return "—"
        return f"{fmean(group):+.2f} pp · {sum(n > 0 for n in group)}/{len(group)} days positive"

    for name in _KEYS:
        if max(len(values[horizon, name]) for horizon in ("5m", "15m")) >= 2:
            out.append(dict(label=f"{FACTORS[name]} · across days", value="5 min · " + fmt("5m", name),
                            note="15 min · " + fmt("15m", name) +
                                 ". Bid movement for minus against, in percentage points. Two paired days minimum."))
    return out
