"""After-close diagnostics for the improvement report.

Read only published results. No engine imports, tick reads, re-scoring of a market
state or hypothetical fills. Missing or damaged sources do not fabricate a zero.
"""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
import math
from pathlib import Path


IST = timezone(timedelta(hours=5, minutes=30))
FACTORS = {
    "anchor": "AVWAP", "stocks": "Nifty breadth", "flow": "Order flow",
    "position": "Open interest", "structure": "Support & resistance",
    "sellers": "Seller pressure", "combined": "Combined evidence",
}
MB = 1024 * 1024


def _number(x):
    return type(x) in (int, float) and math.isfinite(x) and abs(x) < 1e13


def _clock(ts):
    return datetime.fromtimestamp(ts, IST).strftime("%H:%M:%S")


def _rows(path, limit=16, maximum=30000):
    """Bound both the read and the number of records. Fail the section on a torn log."""
    size = path.stat().st_size
    if not 0 < size <= limit * MB:
        raise ValueError
    with path.open("rb") as f:
        left = size
        for _ in range(maximum):
            line = f.readline(MB + 1)
            if not line:
                break
            left -= len(line)
            if left < 0 or len(line) > MB:
                raise ValueError
            item = json.loads(line)
            if not isinstance(item, dict):
                raise ValueError
            yield item
        if left or path.stat().st_size != size:
            raise ValueError


def _small_json(path):
    with path.open("rb") as f:
        raw = f.read(MB + 1)
    if len(raw) > MB:
        raise ValueError
    return json.loads(raw)


def _metric(out, label, value, note):
    out["metrics"].append(dict(label=label, value=str(value), note=note))


def _closed_units(entry, sale):
    """Prove units from this account, not the signal book or a hardcoded lot.

    With a whole-lot order, neighbouring possible quantities differ by at
    least 'lots' units. A sufficiently small price move cannot disambiguate
    those quantities after paise rounding, so omit the bid peak.
    """
    lots = entry["lots"]
    if type(lots) is not int or lots <= 0:
        return None
    buy, sell, fee = (sale.get(k) for k in ("fill_entry", "fill_exit", "fees_rs"))
    if not all(_number(x) for x in (buy, sell, fee)) or min(buy, sell) <= 0 or fee < 0:
        return None
    diff = (sell - buy) * lots
    if abs(diff) <= .021:
        return None
    gross = sale["net_rs"] + fee
    units = lots * round(gross / diff)
    if 0 < units < 1e8 and abs(units * (sell - buy) - gross) <= .01001:
        return units
    return None


def _journal(path, start, out):
    """Count sibling signals once per engine moment using the funnel's event keys."""
    entries, counts, fired = {}, Counter(), set()
    active = None
    previous = start
    flat, last, waiting = 0.0, start + 9 * 3600 + 15 * 60, False
    close = start + 15 * 3600 + 30 * 60
    for row in _rows(path):
        ts, kind = row["t"], row["event"]
        if (not _number(ts) or not previous <= ts < start + 86400 or not isinstance(kind, str)
                or row.get("time") != _clock(ts)):
            raise ValueError
        previous = ts
        counts[kind] += 1
        if kind == "flat" and "blackout" in str(row.get("why") or "") and start + 9 * 3600 + 900 <= ts <= close:
            counts["flat_blackout"] += 1
        now = min(close, max(ts, last))
        flat += (now - last) if waiting else 0
        last = now
        if kind in {"owner", "occupied", "pending", "lost_priority", "rule_block", "unaffordable"}:
            fired.add(round(ts, 3))
        if kind == "flat" and not active:
            waiting = row.get("why") == "flat: no eligible trigger"
        elif kind in {"exit", "release", "handover", "unaffordable", "adjustment"}:
            waiting = True
        elif kind in {"owner", "entry"}:
            waiting = False
        if kind == "entry":
            trigger = row.get("trigger")
            key = (row["key"], ts, row["book"], trigger)
            if (active or key in entries or not _number(trigger) or not start <= trigger <= ts
                    or any(not isinstance(s, str) or not 0 < len(s) <= 120 for s in (key[0], key[2]))):
                raise ValueError
            active = entries[key] = dict(book=row["book"], time=_clock(ts), filled_at=ts, contract=row["key"],
                                         lots=row.get("lots"), exit=None, net=None, units=None)
        elif kind == "exit":
            if not active or (row["key"], row["book"]) != (key[0], key[2]):
                raise ValueError
            active["exit"] = ts
            if (_number(row.get("net_rs")) and row.get("fill_in") in ("sweep", "touch")
                    and row.get("fill_out") in ("sweep", "touch") and not row.get("unpriced")):
                active["net"] = row["net_rs"]
                active["units"] = _closed_units(active, row)
                active["fill_basis"] = row["fill_in"] + "/" + row["fill_out"]
            active = None
        if len(entries) > 512:
            raise ValueError
    if waiting:
        flat += max(0, min(close, previous + 60 if previous < close - 120 else close) - last)
    funnel = {name: counts[name] for name in ("owner", "occupied", "rule_block", "release", "unaffordable", "pending",
                                             "lost_priority", "entry", "exit")}
    funnel.update(moments=len(fired), quiet_minutes=round(flat / 60), blackout=counts["flat_blackout"])
    out["detail"]["funnel"] = funnel
    _metric(out, "Pool signals", f"{len(fired)} moments · {len(entries)} fills",
            f"{counts['rule_block']} blocked · {counts['occupied']} occupied · {counts['release']} released. "
            f"About {flat/60:.0f} min flat without a trigger, 09:15–15:30 IST.")
    if active:
        out["issues"].append("An entry has no recorded exit. Its outcome is excluded.")
    if sum(e["net"] is not None for e in entries.values()) < counts["exit"]:
        out["issues"].append("Unpriced or missing after-cost results were excluded from score comparisons.")
    return entries


def _stage(v, key, trade):
    """The signal and the first held frame are never substitutes for 'before'."""
    contract, fill, _, trigger = key
    stage, at, delivered = v["stage"], v.get("at"), v.get("delivered")
    strike, side = contract.split("|")[-2:]
    if (v.get("missing") or v.get("contract") != [int(strike), side]
            or not _number(at) or not _number(delivered) or delivered + .001 < at):
        return False
    if stage == "before":
        return (v.get("event") == trigger and trigger - 2 <= at <= trigger
                and delivered <= trigger and v.get("holding") is False)
    if v.get("holding") is not True:
        return False
    end = trade["exit"]
    if stage == "fill":
        return (v.get("event") == fill and fill <= at <= fill + 2
                and (end is None or max(at, delivered) < end))
    return stage == "sale" and end is not None and v.get("event") == end and max(fill, end - 5) <= at <= end


def _scores(six):
    """Per-option signed contributions, not raw Nifty direction or the separate call dial."""
    points = {}
    for k, budget, coverage, value, *_ in six.get("rows", []):
        if (k in FACTORS and k != "combined" and _number(coverage) and 0 < coverage <= 1 and _number(value)
                and _number(budget) and 0 < budget <= 100 and abs(value) <= budget):
            if k in points:
                raise ValueError
            points[k] = value
    if six.get("essential") is True and _number(six.get("score")) and abs(six["score"]) <= 100:
        points["combined"] = six["score"]
    return points


def _score_rows(records):
    rows = []
    for key, name in FACTORS.items():
        available = [e for e in records if key in e["points"]]
        pairs = [(e["points"][key], e["net"]) for e in available if e["net"] is not None]
        def wins(side):
            results = [net for score, net in pairs if score * side > 0]
            return f"{sum(x > 0 for x in results)}/{len(results)}" if results else "—"
        rows.append(dict(name=name, sample=f"{len(available)}/{len(records)}",
                         result=f"For {wins(1)} · Against {wins(-1)}" if pairs else "No matched result",
                         note=f"Net wins / closes by sign before the trigger · {sum(v == 0 for v, _ in pairs)} neutral"))
    return rows


def _sampled_path(records):
    """Glue per-trade excursions to booked cash without re-reading or ordering a tape.

    One position at a time. The worst decline either starts at a previous
    high, starts and ends within this hold, or ends at the booked sale.
    Missing marks stay missing. No peak is assumed to be an obtainable sale.
    """
    samples = sum(t["bid_samples"] for t in records)
    marked = sum(bool(t["bid_samples"]) for t in records)
    latest = max((t["last_bid_s"] for t in records if t["bid_samples"]), default=None)
    result = dict(bid_samples=samples, marked_trades=marked, latest_bid_at=_clock(latest) if latest else None,
                  sampled_drawdown_rs=None)
    if not samples or any(t["net"] is None for t in records):
        return result
    balance = peak = drawdown = 0
    for trade in records:
        if trade["bid_samples"]:
            drawdown = max(drawdown, peak - (balance + trade["lowest_bid_net"]), trade["held_drawdown"])
            peak = max(peak, balance + trade["full_bid_peak"])
        balance += trade["net"]
        drawdown = max(drawdown, peak - balance)
        peak = max(peak, balance)
    result["sampled_drawdown_rs"] = round(drawdown, 2)
    return result


def _observe(path, day, start, trades, out):
    workers, versions = set(), set()
    counters = {}
    for e in trades.values():
        e.update(points={}, held=0, graded=0, first_grade_s=None, full_bid_peak=None, probability=None,
                 before=None, fill=None, sale=None, missing_bid=False, bid_samples=0, last_bid_s=None,
                 lowest_bid_net=None, held_drawdown=0, first_positive_s=None)
    for row in _rows(path, limit=320, maximum=90000):
        if row.get("day") != day or not _number(row.get("at")) or not start <= row["at"] < start + 86400:
            raise ValueError
        if isinstance(row.get("worker"), str) and len(row["worker"]) < 100:
            workers.add(row["worker"])
        # Workers may resume persisted counters. A sum would double count.
        for name in ("gaps", "ageRejected"):
            if type(row.get(name)) is int and row[name] >= 0:
                counters[name] = max(counters.get(name, 0), row[name])
        for v in row.get("vectors", []):
            stage = v["stage"]
            if stage not in ("before", "fill", "sale"):
                continue
            key = tuple(json.loads(v["trade"]))
            if key not in trades or not _stage(v, key, trades[key]):
                continue
            e = trades[key]
            if e[stage] is not None:
                raise ValueError
            six = v["six"]
            e[stage] = str(six.get("grade") or "Unavailable")[:60]
            if stage == "before":
                call = v.get("call") or {}
                version = [v.get("schema"), six.get("gradeVersion"), call.get("version"), call.get("sw")]
                if not all(type(x) is int for x in version[:3]) or not isinstance(version[3], list):
                    versions.add(None)
                else:
                    token = json.dumps(version, separators=(",", ":"))
                    versions.add(token if len(token) < 500 else None)
                e["before_age_s"] = round(key[3] - v["at"], 3)
                e["points"] = _scores(six)
            if stage == "fill":
                e["fill_grade"] = "combined" in _scores(six)
                e["missing_bid"] = not _number(v.get("size", {}).get("topBid"))
                p = v.get("readings", {}).get("winchance", {}).get("from", {}).get("p")
                if _number(p) and 0 <= p <= 100:
                    e["probability"] = p
        if not row.get("trade"):
            continue
        contract, at, trigger, source = row["trade"]
        e = trades.get((contract, at, source, trigger))
        t = row["at"]
        if e is None or t < at or (e["exit"] and t > e["exit"]):
            continue
        e["held"] += 1
        reading = row.get("reading")
        if reading and _number(reading[2]) and reading[4] is True and not row.get("pause") and not row.get("halted"):
            e["graded"] += 1
            if e["first_grade_s"] is None:
                e["first_grade_s"] = round(t - at, 3)
        bid = row.get("heldExit") or {}
        net = bid.get("netRs")
        if (_number(net) and _number(bid.get("bidSweep")) and bid["bidSweep"] > 0
                and e["exit"] is not None and t < e["exit"]
                and bid.get("contract") == "|".join(contract.split("|")[-2:])
                and type(bid.get("units")) is int and bid["units"] == e["units"]
                and row["contract"][2] == bid["units"]
                and all(_number(bid.get(k)) and at <= bid[k] <= t for k in ("quoteAt", "depthAt"))
                and _number(bid.get("validUntil")) and t <= bid["validUntil"]
                and t - min(bid["quoteAt"], bid["depthAt"]) <= 3 and not row.get("halted")):
            if e["last_bid_s"] is not None and t <= e["last_bid_s"]:
                continue
            e["last_bid_s"] = t
            e["bid_samples"] += 1
            if net > 0 and e["first_positive_s"] is None:
                e["first_positive_s"] = round(t - at, 3)
            if e["lowest_bid_net"] is None or net < e["lowest_bid_net"]:
                e["lowest_bid_net"] = net
            if e["full_bid_peak"] is None or net > e["full_bid_peak"]:
                e["full_bid_peak"] = net
                e["peak_at"] = _clock(t)
            e["held_drawdown"] = max(e["held_drawdown"], round(e["full_bid_peak"] - net, 3))
    records = list(trades.values())
    count = len(records)
    path_stats = _sampled_path(records)
    path_stats["counter_max"] = counters
    if counters.get("gaps") or counters.get("ageRejected"):
        out["issues"].append(f"{counters.get('gaps', 'An unknown number of')} readings arrived late and "
                             f"{counters.get('ageRejected', 'an unknown number')} were refused as too old. "
                             "Whether every exchange price was received cannot be proven.")
    if not count:
        out["scores"] = _score_rows([])
        out["detail"]["observer"] = path_stats
        return
    held, graded = (sum(e[k] for e in records) for k in ("held", "graded"))
    before = sum(bool(e["points"]) for e in records)
    fills = sum(bool(e.get("fill_grade")) for e in records)
    sales = sum(bool(e["sale"]) for e in records)
    closed = sum(bool(e["exit"]) for e in records)
    missing_bid = sum(e["missing_bid"] for e in records)
    out["detail"]["score_version"] = next(iter(versions)) if len(versions) == 1 else None
    if len(versions) > 1 or None in versions:
        out["issues"].append("Mixed or incomplete pre-trigger scoring versions. Comparisons withheld.")
    else:
        out["scores"] = _score_rows(records)
    out["detail"]["trade_evidence"] = records
    graded_before = sum("combined" in e["points"] for e in records)
    out["detail"]["observer"] = dict(workers=len(workers), before=before, fills=fills, sales=sales,
                                     graded_before=graded_before,
                                     held=held, graded=graded, closed=closed, missing_bid=missing_bid, **path_stats)
    _metric(out, "Evidence at entry", f"{graded_before}/{count} graded before the trigger",
            f"{before}/{count} had readings just before the signal. The reading at the fill instant is never "
            "available: the order-book frame is always a second older than the fill. The reading before the signal is the entry grade.")
    _metric(out, "While holding", f"{graded:,}/{held:,} rows graded" if held else "No held rows",
            f"{sales}/{closed} exits with evidence · {len(workers)} observer instances. Rows describe coverage during trades.")
    dd = path_stats["sampled_drawdown_rs"]
    _metric(out, "Sampled intraday drawdown", f"₹{dd:,.2f}" if dd is not None else "Unavailable",
            f"At least this much. Full-size bid on {path_stats['bid_samples']:,} of {held:,} readings while holding "
            f"({path_stats['marked_trades']}/{count} trades). A deeper fall between readings would not show.")
    if before < count:
        out["issues"].append(f"Timely pre-trigger evidence missing on {count-before} of {count} entries.")
    if sales < closed:
        out["issues"].append(f"Evidence at exit was missing on {closed-sales} of {closed} closes.")
    matched = [(e["probability"] / 100, e["net"] > 0) for e in records if e["probability"] is not None and e["net"] is not None]
    if matched:
        error = sum((p - y) ** 2 for p, y in matched) / len(matched)
        out["detail"]["fill_brier"] = round(error, 6)
        # One number per book, the same for every one of its trades: a record, not a forecast.
        constant = len({round(p, 4) for p, _ in matched}) <= 2
        _metric(out, "Book's past win rate at entry", f"{sum(p for p, _ in matched)/len(matched):.1%} mean",
                f"{sum(y for _, y in matched)}/{len(matched)} won after charges today. "
                + ("The same figure for every trade of a book, so it cannot tell one trade from another."
                   if constant else f"Error {error:.3f}; a coin toss scores 0.250, lower is better."))
    else:
        _metric(out, "Book's past win rate at entry", "Unavailable", "No recorded figure matched to an after-cost close.")


def _forecasts(paper, day, start, out):
    """Forecast service target: +5% before −5% within 300s. Not the account's win chance."""
    issued, outcomes = {}, {}
    for r in _rows(paper / f"forecasts_{day}.jsonl", limit=48, maximum=60000):
        if r.get("day") != day:
            raise ValueError
        if r["role"] != "sample":
            continue
        fid = r["forecast_id"]
        ts = r["issued_t"]
        if (not isinstance(fid, str) or not fid or len(fid) > 100 or fid in issued
                or not _number(ts) or not start <= ts < start + 86400):
            raise ValueError
        spec, p = r["target_spec"], r["forecast"]["pT"].get("300")
        compatible = (spec.get("barrier") == .05 and spec.get("entry") == "ask" and spec.get("mark") == "bid"
                      and spec.get("delay_s") == 1 and spec.get("label_version") == 2 and 300 in spec["horizons"]
                      and _number(r.get("feature_cutoff_t")) and r["feature_cutoff_t"] <= ts
                      and date.fromisoformat(r["training_cutoff"]).isoformat() < day and _number(p) and 0 <= p <= 1)
        issued[fid] = (ts, p if compatible else None)
    for r in _rows(paper / f"outcomes_{day}.jsonl", limit=32, maximum=60000):
        fid = r["forecast_id"]
        if r["kind"] != "outcome" or fid not in issued:
            continue
        # A recovered sample can receive the explicit restart marker with
        # t=0. It has no label, but the other forecasts remain evaluable.
        restart = r.get("status") == "restart" and r.get("t") == 0
        if (fid in outcomes or not _number(r.get("t"))
                or not (restart or issued[fid][0] <= r["t"] < start + 86400)):
            raise ValueError
        label = (r.get("first") or {}).get("300")
        elapsed = r["t"] - issued[fid][0]
        if elapsed < 1 or (label == "N" and elapsed < 301):
            label = None
        outcomes[fid] = (r["status"], label)
    scored, lapse, unlinked, other = [], 0, 0, 0
    for fid, (_, p) in issued.items():
        if fid not in outcomes:
            unlinked += 1
            continue
        status, label = outcomes[fid]
        if status == "L":
            lapse += 1
        elif status == "ok" and p is not None and label in ("T", "A", "N"):
            scored.append((p, label == "T"))
        else:
            other += 1
    error = sum((p - y) ** 2 for p, y in scored) / len(scored) if scored else None
    rate = sum(y for _, y in scored) / len(scored) if scored else None
    out["detail"]["forecasts"] = dict(samples=len(issued), scored=len(scored), lapsed=lapse,
                                      unlinked=unlinked, excluded=other,
                                      brier=round(error, 6) if error is not None else None)
    _metric(out, "5-minute option forecasts", f"{len(scored):,}/{len(issued):,} scored" if issued else "No samples",
            (f"+5% before −5% · error {error:.3f}; always saying the day's rate would score {rate*(1-rate):.3f}, "
             f"a coin toss 0.250. Lower is better. " if scored else "") +
            f"{lapse} lapsed · {unlinked} unlinked · {other} excluded. Overlapping samples, separate from trades.")


def _performance(path, day, out):
    count = slow = windows = 0
    worst = worst_p95 = 0.0
    minute = ""
    for r in _rows(path, maximum=5000):
        if r["wall"][:10] != day:
            raise ValueError
        # Window start, not a per-tick filter. Exclude the post-close catch-up
        # window (it may run minutes) and keep start-up separate.
        label = datetime.strptime(r["mkt"], "%H:%M").strftime("%H:%M")
        if not "09:15" <= label < "15:45":
            continue
        if (type(r["n"]) is not int or type(r["over300"]) is not int
                or not 0 <= r["over300"] <= r["n"] or not _number(r["max"]) or not _number(r["p95"])
                or min(r["max"], r["p95"]) < 0):
            raise ValueError
        windows += 1
        count += r["n"]
        slow += r["over300"]
        if r["max"] > worst:
            worst, minute = r["max"], r["mkt"][:5]
        worst_p95 = max(worst_p95, r["p95"])
    if not windows or not count:
        raise ValueError
    out["detail"]["performance"] = dict(windows=windows, cycles=count, over300=slow, worst_ms=worst,
                                        peak_window=minute, worst_window_p95=worst_p95)
    _metric(out, "Engine cycles over 300 ms", f"{slow:,} of {count:,}",
            f"Slowest {worst:,.1f} ms around {minute}. In the worst minute, 95 in 100 cycles took under {worst_p95:,.1f} ms. 09:15–15:44.")


def _sr(path, day, out):
    """Check observer journal continuity. Open positions never contribute a settled daily result."""
    revision, policy, last = 0, None, None
    sold = 0
    total, last_at = 0, 0
    for r in _rows(path, limit=64, maximum=25000):
        x, events = r["account"], r["events"]
        if (not events or x["day"] != day or x.get("disabled") or x["revision"] != revision + len(events)
                or (policy is not None and x["policy"] != policy) or not _number(x["cash"])
                or not _number(x["start"]) or x["start"] <= 0
                or not isinstance(x["policy"], str) or not x["policy"]
                or (last and (last.get("ended") or x["start"] != last["start"]))
                or not all(type(x[k]) is int and x[k] >= 0 for k in ("signals", "closed", "skipped"))):
            raise ValueError
        for event in events:
            when = event["at"]
            if (not _number(when) or when < last_at or when > x["at"] or
                    datetime.fromtimestamp(when, IST).date().isoformat() != day):
                raise ValueError
            last_at = when
            if event["kind"] == "sold":
                trade = event["trade"]
                if (not all(_number(trade[k]) for k in ("net", "exit", "entry", "fees"))
                        or type(trade["qty"]) is not int or trade["qty"] <= 0
                        or min(trade["entry"], trade["exit"]) <= 0 or trade["fees"] < 0
                        or abs((trade["exit"] - trade["entry"]) * trade["qty"] - trade["fees"] - trade["net"]) > .01001):
                    raise ValueError
                sold += 1
                total += round(trade["net"] * 100)
        if (x["closed"] != sold or round((x["cash"] - x["start"]) * 100) != total
                or bool(x.get("ended")) != (events[-1].get("kind") == "end")):
            raise ValueError
        policy, revision, last = x["policy"], x["revision"], x
    settled = (last.get("ended") is True and not last.get("pos") and not last.get("pending")
               and not last.get("arm") and not last.get("warning"))
    net = round(last["cash"] - last["start"], 2) if settled else None
    if not last["signals"] and not last["closed"]:
        out["highlights"].append("The S/R paper book has not traded yet.")
    out["detail"]["sr"] = dict(signals=last["signals"], closes=last["closed"], skipped=last["skipped"],
                               settled=settled, reported_net=net)
    if not settled:
        out["issues"].append("S/R paper journal unfinished, warned or still holding. Net withheld.")
    _metric(out, "S/R extremes paper book", f"{last['signals']} signals · {last['closed']} closed",
            (f"Observer reports ₹{net:+,.2f} net. " if settled else "Result withheld. ") +
            "Independent observer experiment, outside the live account.")


def _lab(path, day, out):
    report = _small_json(path)
    record, decision = report["all"], report["last_decision"]
    if decision["day"] != day or report["written"][:10] != day or report["rule"] != "PR-003":
        raise ValueError
    lo, hi = record["interval90"]
    if not (_number(lo) and _number(hi) and lo <= hi and 0 <= record["trained_better"] <= record["days"]):
        raise ValueError
    _metric(out, "Forecast Lab · futures", str(decision["live_procedure"])[:32],
            f"Trained model ahead on {record['trained_better']}/{record['days']} dates. "
            + ("The gap is within chance." if lo <= 0 <= hi else "The gap is larger than chance alone would give."))


def _pair_table(table, day, out):
    model = _small_json(table)
    cutoff = date.fromisoformat(model["last"]).isoformat()
    if cutoff > day or model.get("version") != 1 or type(model["trades"]) is not int:
        raise ValueError
    _metric(out, "Pair calibration file", f"Through {cutoff}",
            f"{model['trades']} earlier trades · file on disk when reviewed. Shown odds checked separately at fills.")


def analyze(data_dir, day):
    """Small, JSON-only result. Call in the nightly process, never in the tick or web path."""
    out = dict(highlights=[], metrics=[], issues=[], scores=[], detail={})
    try:
        when = date.fromisoformat(day)
        if when.isoformat() != day:
            raise ValueError
        start = datetime(when.year, when.month, when.day, tzinfo=IST).timestamp()
    except (TypeError, ValueError, OverflowError):
        out["issues"].append("Invalid session date. Evidence unavailable.")
        return out
    base = Path(data_dir)
    paper = base / "paper"

    def section(label, fn, *args):
        # Optional diagnostics cannot invalidate the monetary ledger. A corrupt
        # section is discarded in full, including counters before the bad line.
        fragment = dict(highlights=[], metrics=[], issues=[], scores=[], detail={})
        try:
            result = fn(*args, fragment)
            json.dumps(fragment, allow_nan=False)
        except FileNotFoundError:
            _metric(out, label, "Unavailable", "No saved record.")
            return None
        except (OSError, KeyError, IndexError, AttributeError, TypeError, ValueError, ArithmeticError, RecursionError):
            out["issues"].append(f"{label} unavailable. Check the session date, version and integrity of the records.")
            return None
        out["detail"].update(fragment.pop("detail"))
        for key, values in fragment.items():
            out[key].extend(values)
        return result

    trades = section("Live journal", _journal, paper / f"conductor_{day}.jsonl", start)
    if trades is not None:
        section("Observer evidence", _observe, base / "evidence" / f"{day}.jsonl", day, start, trades)
        f = out["detail"]["funnel"]
        if f["moments"] and f["moments"] == f["owner"] == f["entry"] and not f["rule_block"] and not f["occupied"]:
            out["highlights"].append(f"The account refused none of the {f['moments']} signals its two books raised. "
                                     "Signals the books did not raise are not counted here.")
    section("S/R extremes paper book", _sr, base / "evidence" / f"sr-paper-{day}.jsonl", day)
    section("Pair calibration file", _pair_table, Path(__file__).parents[1] / "engine" / "summit_odds_pair.json", day)
    section("5-minute option forecasts", _forecasts, paper, day, start)
    section("Forecast Lab", _lab, base / "forecast_lab" / "record_summary.json", day)
    section("Engine cycles", _performance, base / "logs" / f"perf_{day}.jsonl", day)
    return out
