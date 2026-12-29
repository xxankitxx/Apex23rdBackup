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


def _rows(path, limit=16, maximum=30000, *, require_newline=False):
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
            if left < 0 or len(line) > MB or (require_newline and not line.endswith(b"\n")):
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
    from apex import config
    ends = [config.VARIANTS[name].get("pb_entry_end") for name in config.PAIR_BOOKS]
    opening = start + config.mins(config.SUPPRESS_UNTIL)*60
    cutoff = start + max(config.mins(end or config.LAST_ENTRY) for end in ends)*60
    eligible = before_open = after_cutoff = unknown = 0.
    entries, counts, fired = {}, Counter(), set()
    used, exhausted, single_book_s = set(), None, 0.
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
        if waiting:
            until = min(now, last+60) if now-last > 180 else now
            unknown += now-until
            flat += until-last
            eligible += max(0, min(until, cutoff)-max(last, opening))
            if exhausted is not None:
                single_book_s += max(0, min(until, cutoff)-max(last, opening, exhausted))
            before_open += max(0, min(until, opening)-last)
            after_cutoff += max(0, until-max(last, cutoff))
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
            if row.get("book") == "spot_orb45":
                used.add(str(row.get("key")).split("|")[-1])
                if exhausted is None and {"CE", "PE"} <= used:
                    exhausted = ts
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
                if active["units"]:
                    active["paid_rs"] = round(active["units"] * row["fill_entry"], 2)
                active["fill_basis"] = row["fill_in"] + "/" + row["fill_out"]
            active = None
        if len(entries) > 512:
            raise ValueError
    if waiting:
        until = min(close, previous + 60 if previous < close - 120 else close)
        flat += max(0, until-last)
        unknown += max(0, close-until)
        eligible += max(0, min(until, cutoff)-max(last, opening))
        if exhausted is not None:
            single_book_s += max(0, min(until, cutoff)-max(last, opening, exhausted))
        before_open += max(0, min(until, opening)-last)
        after_cutoff += max(0, until-max(last, cutoff))
    funnel = {name: counts[name] for name in ("owner", "occupied", "rule_block", "release", "unaffordable", "pending",
                                             "lost_priority", "entry", "exit")}
    funnel.update(moments=len(fired), quiet_minutes=round(flat / 60), blackout_rows=counts["flat_blackout"],
                  eligible_quiet_minutes=round(eligible/60,1), pre_entry_minutes=round(before_open/60,1),
                  after_cutoff_minutes=round(after_cutoff/60,1), unwitnessed_minutes=round(unknown/60,1))
    out["detail"]["funnel"] = funnel
    funnel.update(orb_both_seen=_clock(exhausted) if exhausted else None, quiet_after_orb_min=round(single_book_s/60,1))
    if exhausted:
        _metric(out, "Opening range · both sides used", _clock(exhausted),
                f"Both directions filled by this time. {single_book_s/60:.1f} of the quiet buying minutes "
                "came afterwards. Only the pullback could still fire, subject to its own rules.")
    _metric(out, "Pool signals", f"{len(fired)} moments · {len(entries)} fills",
            f"{counts['rule_block']} blocked · {counts['occupied']} occupied · {counts['release']} released. "
            f"Flat without a recorded eligible trigger · {flat/60:.1f} min. Within configured buying hours "
            f"{_clock(opening)[:5]}–{_clock(cutoff)[:5]} · {eligible/60:.1f} min. Before · {before_open/60:.1f}, "
            f"after · {after_cutoff/60:.1f}. Unwitnessed gaps · {unknown/60:.1f} min. "
            "A book can finish earlier. Internal refusals may be unrecorded.")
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
                 lowest_bid_net=None, held_drawdown=0, first_positive_s=None,
                 longest_gap_s=0, five_pct_run=0, five_pct_span_s=0, bid_gaps=0, _run=0,
                 _last_depth=None, _since=None, _worker=None, off_band=0)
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
                if "scoreBuild" in row:
                    if not isinstance(row["scoreBuild"], str) or len(row["scoreBuild"]) != 24:
                        versions.add(None)
                    version.append(row["scoreBuild"])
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
        reason = (row.get("detail") or [])[2:3]
        if reason and isinstance(reason[0],list) and len(reason[0]) >= 5 and "outside ATM" in str(reason[0][4]):
            e["off_band"] += 1
        if reading and _number(reading[2]) and reading[4] is True and not row.get("pause") and not row.get("halted"):
            e["graded"] += 1
            if e["first_grade_s"] is None:
                e["first_grade_s"] = round(t - at, 3)
        bid = row.get("heldExit") or {}
        if row.get("halted") or row.get("pause") or row.get("worker") != e["_worker"] or (row.get("quoteClock") or {}).get("guard"):
            e["_run"], e["_since"], e["_worker"] = 0, None, row.get("worker")
            if row.get("halted") or row.get("pause") or (row.get("quoteClock") or {}).get("guard"):
                continue
        net = bid.get("netRs")
        if (_number(net) and _number(bid.get("bidSweep")) and bid["bidSweep"] > 0
                and e["exit"] is not None and t < e["exit"]
                and bid.get("contract") == "|".join(contract.split("|")[-2:])
                and type(bid.get("units")) is int and bid["units"] == e["units"]
                and row["contract"][2] == bid["units"]
                and all(_number(bid.get(k)) and at <= bid[k] <= t for k in ("quoteAt", "depthAt"))
                and _number(bid.get("validUntil")) and t <= bid["validUntil"]
                and t - min(bid["quoteAt"], bid["depthAt"]) <= 3 and not row.get("halted") and not row.get("pause")):
            if e["last_bid_s"] is not None and t <= e["last_bid_s"]:
                continue
            gap = t - (e["last_bid_s"] or at)
            e["longest_gap_s"] = max(e["longest_gap_s"], gap)
            e["bid_gaps"] += int(gap > 3)
            if gap > 3 or (e["_last_depth"] and bid["depthAt"]-e["_last_depth"] > 3) or not e.get("paid_rs") or net < .05 * e["paid_rs"]:
                e["_run"] = 0
                e["_since"] = None
            if e.get("paid_rs") and net >= .05 * e["paid_rs"] and (e["_last_depth"] is None or bid["depthAt"] > e["_last_depth"]):
                e["_since"] = e["_since"] or bid["depthAt"]
                e["_run"] += 1
                e["five_pct_run"] = max(e["five_pct_run"], e["_run"])
                if e["_run"] >= 3:
                    e["five_pct_span_s"] = max(e["five_pct_span_s"], round(bid["depthAt"]-e["_since"], 3))
            e["_last_depth"] = max(e["_last_depth"] or 0, bid["depthAt"])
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
        else:
            e["_run"], e["_since"] = 0, None
    records = list(trades.values())
    for e in records:
        e.pop("_run")
        e.pop("_since")
        e.pop("_worker")
        e.pop("_last_depth")
        if e.get("exit") is not None:
            e["longest_gap_s"] = round(max(e["longest_gap_s"], e["exit"]-(e["last_bid_s"] or e["filled_at"])), 3)
        else:
            e["longest_gap_s"] = None
    count = len(records)
    path_stats = _sampled_path(records)
    path_stats["longest_gap_s"] = max((t["longest_gap_s"] for t in records if t["longest_gap_s"] is not None), default=None)
    path_stats["outside_band"] = sum(t["off_band"] for t in records)
    path_stats["counter_max"] = counters
    if counters.get("gaps") or counters.get("ageRejected"):
        out["issues"].append(f"{counters.get('gaps', 'An unknown number of')} gaps between updates and "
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
    _metric(out, "Evidence at entry", f"{graded_before}/{count} graded before the trigger" if before else "Pre-trigger readings unavailable",
            f"{before}/{count} had readings before the signal. {fills}/{count} graded on the first held frame. "
            "Depth predating purchase cannot qualify that frame. Only the earlier pre-trigger reading grades entry.")
    if path_stats["outside_band"]:
        out["issues"].append(f"{path_stats['outside_band']:,} held readings lacked queue evidence outside the ATM band.")
    _metric(out, "While holding", f"{graded:,}/{held:,} rows graded" if held else "No held rows",
            f"{sales}/{closed} exits with evidence · {len(workers)} observer instances. Rows describe coverage during trades.")
    dd = path_stats["sampled_drawdown_rs"]
    _metric(out, "Sampled intraday drawdown", f"₹{dd:,.2f}" if dd is not None else "Unavailable",
            f"At least this much. Full-size bid on {path_stats['bid_samples']:,} of {held:,} readings while holding "
            f"({path_stats['marked_trades']}/{count} trades). Longest gap including entry and exit · "
            f"{path_stats['longest_gap_s'] if path_stats['longest_gap_s'] is not None else 'unknown'} s. A deeper fall may be hidden.")
    if before < count:
        out["issues"].append(f"Timely pre-trigger evidence missing on {count-before} of {count} entries.")
    if before > graded_before:
        out["issues"].append(f"{before-graded_before} pre-trigger readings had partial evidence only. Entry grades withheld on these trades.")
    if sales < closed:
        out["issues"].append(f"Evidence at exit was missing on {closed-sales} of {closed} closes.")
    matched = [(e["probability"] / 100, e["net"] > 0) for e in records if e["probability"] is not None and e["net"] is not None]
    if matched:
        error = sum((p - y) ** 2 for p, y in matched) / len(matched)
        out["detail"]["fill_brier"] = round(error, 6)
        # One number per book, the same for every one of its trades: a record, not a forecast.
        by_book = {}
        for e in records:
            if e["probability"] is not None and e["net"] is not None:
                by_book.setdefault(e["book"], set()).add(e["probability"])
        constant = all(len(values) == 1 for values in by_book.values())
        out["detail"]["within_book_variation"] = not constant
        _metric(out, "Book's past win rate at entry", f"{sum(p for p, _ in matched)/len(matched):.1%} mean",
                f"{sum(y for _, y in matched)}/{len(matched)} won after charges today. "
                + ("No variation within books. Individual forecast comparison withheld. Coin-toss reference 0.250."
                   if constant else f"Record error {error:.3f} vs 0.250 for a coin toss. Lower is better."))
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
            (f"+5% before −5% · error {error:.3f}. The day's rate, known only afterwards, scores {rate*(1-rate):.3f}, "
             f"a coin toss 0.250. Lower is better. " if scored else "") +
            f"{lapse} lapsed · {unlinked} unlinked · {other} excluded. Overlapping samples, separate from trades.")


def _guard(path, start, trades, out):
    opening, end = start+33300, start+56700
    active, intervals, unmatched, events = None, [], 0, 0
    for row in _rows(path):
        if row.get("k") != "GAP":
            continue
        ts = row["mkt_t"]
        if not _number(ts) or not start <= ts < start+86400 or _clock(ts) != row["t"]:
            raise ValueError
        events += 1
        if row["x"].startswith("data gap:"):
            unmatched += int(active is not None)
            active = ts
        elif row["x"].startswith("data back after ") and active is not None and ts > active:
            bucket = ("outside" if ts <= opening or active >= end else "opening"
                      if active < opening + 1 else "session")
            intervals.append(dict(at=_clock(active), back=_clock(ts), seconds=round(ts-active,3),
                                  session_s=max(0,min(end,ts)-max(opening,active)), bucket=bucket,
                                  held=any(t["filled_at"] < ts and (t.get("exit") or end)>active
                                           for t in (trades or {}).values()) if trades is not None else None))
            active = None
        else:
            unmatched += 1
    unmatched += int(active is not None)
    inner = [i for i in intervals if i["bucket"] == "session"]
    seconds = round(sum(i["session_s"] for i in inner), 3)
    held = sum(i["held"] is True for i in inner) if trades is not None else None
    out["detail"]["guard"] = dict(intervals=intervals, unmatched=unmatched, held=held,
                                   observed_s=seconds if events else None, complete=bool(events and not unmatched))
    _metric(out, "Engine entry pauses", (f"{seconds:.1f}s across {len(inner)} pauses" if events else "No paired evidence"),
            f"After opening through 15:45 · {held if held is not None else 'unknown'} while holding. "
            f"{unmatched} unmatched guard events. Opening and post-close pauses separate. "
            "Captured intervals only. Entry pauses do not establish missing ticks.")
    if unmatched:
        out["issues"].append("Incomplete engine pause log. Timed intervals are a lower bound.")


def _performance(path, day, out):
    count = slow = windows = 0
    worst = worst_p95 = 0.0
    minute, ended = "", ""
    first = last = None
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
            worst, minute, ended = r["max"], r["mkt"][:5], r["wall"][11:19]
            first, last = r.get("first_ist"), r.get("last_ist")
            if first and last and not (first[:10] == last[:10] == day and first <= last):
                raise ValueError
        worst_p95 = max(worst_p95, r["p95"])
    if not windows or not count:
        raise ValueError
    rate = round(count / (390*60), 2)
    out["detail"]["performance"] = dict(windows=windows, cycles=count, over300=slow, worst_ms=worst, looks_s=rate,
                                        first_ist=first, last_ist=last,
                                        peak_window=minute, written_at=ended, worst_window_p95=worst_p95)
    _metric(out, "Engine cycles over 300 ms", f"{slow:,} of {count:,}",
            f"Peak {worst:,.1f} ms in window labelled {minute}, written at {ended or 'unknown'}. Worst 95th percentile {worst_p95:,.1f} ms. "
            f"Observed window {first[11:23]}–{last[11:23]} IST." if first and last else
            f"Peak {worst:,.1f} ms, window label {minute}. Exact times unavailable.")
    _metric(out, "Recorded engine cycles per second", f"{rate:.2f} / 10",
            f"{windows} logged windows labelled 09:15–15:44 over 23,400 scheduled seconds. "
            "Includes downtime and boundary effects. This is not a count of exchange ticks.")


def _sr(base, day, out):
    """Keep the historic raw key and show both independent ledger totals on a paired day."""
    from .evolution_sr import compare, lines
    report = compare(base, day)
    books = report["books"]
    if "raw" in books:
        out["detail"]["sr"] = books["raw"]
    if "weighted" in books:
        out["detail"]["sr_weighted"] = books["weighted"]
    paired = day >= "2026-12-29" or "weighted" in books
    if paired:
        out["detail"]["sr_comparison"] = {k:v for k,v in report.items() if k != "books"}
    rows = list(lines(report))
    for name, value, note in rows:
        if paired or name == "Raw":
            _metric(out, "S/R extremes · "+name, value, note)
    if paired:
        if report["issues"]:
            out["issues"].append("S/R shadow comparison · " + ". ".join(report["issues"]))
        if report["booked_delta_rs"] is not None:
            out["highlights"].append("S/R shadow · weighted minus raw · " + rows[-1][1] +
                                     ". Independent paper accounts. Neither contributes to the live account.")
    elif "raw" in books and not books["raw"]["settled"]:
        out["issues"].append("S/R paper journal unfinished, warned or still holding. Net withheld.")


def _sr_levels(base, day, out):
    """Report the observer's paper accounts separately from the ranking pair and the round."""
    from .evolution_sr import _LEVEL_BOOKS, level_lines, level_market_line, level_report
    # Installed after the 29 Dec close. Don't mark older days as missing these journals.
    if day < "2026-12-30" and not any((base/"evidence"/(prefix+day+".jsonl")).exists()
                                    for _, prefix, _ in _LEVEL_BOOKS):
        return
    books, market = level_report(base, day)
    out["detail"]["sr_level_books"] = books
    if market:
        out["detail"]["sr_level_market"] = market
        _metric(out, "S/R levels · shared market activity", *level_market_line(market))
        if not market["available"]:
            out["issues"].append("S/R level activity · " + market["note"])
    for label, value, note in level_lines(books):
        _metric(out, "S/R levels · "+label, value, note)
    missing = [b["label"] for b in books.values() if not b["available"]]
    provisional = [b["label"] for b in books.values() if b["available"] and not b["settled"]]
    if missing:
        out["issues"].append("S/R level journals missing or inconsistent · " + ", ".join(missing))
    if provisional:
        out["issues"].append("S/R level results provisional or unfinished · " + ", ".join(provisional))
    active = [b["label"] for b in books.values() if b["signals"]]
    if active:
        out["highlights"].append("S/R levels · paper signals in " + ", ".join(active) +
                                 ". See each independent account's fills and charges in Evidence.")


def _premium(base, day, trades, out):
    from .premium_review import review, present
    if day >= "2026-12-30" or (base/"evidence"/f"premium-decisions-{day}.jsonl").exists():
        result = review(base, day, trades)
        out["detail"]["premium_lab"] = result
        for title, value, notes in present(result):
            _metric(out, title, value, notes)
        out["issues"].extend(result["issues"])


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
    section("Engine entry pauses", _guard, paper / f"events_{day}.jsonl", start, trades)
    if trades is not None:
        section("Observer evidence", _observe, base / "evidence" / f"{day}.jsonl", day, start, trades)
        f = out["detail"]["funnel"]
        if f["moments"] and f["moments"] == f["owner"] == f["entry"] and not f["rule_block"] and not f["occupied"]:
            out["highlights"].append(f"The account refused none of the {f['moments']} signals its two books raised. "
                                     "Signals the books did not raise are not counted here.")
    section("S/R extremes paper books", _sr, base, day)
    section("S/R level paper books", _sr_levels, base, day)
    section("Premium experiments", _premium, base, day, trades)
    opportunity = base / "evidence" / f"opportunity-{day}.jsonl"
    if opportunity.exists() or day >= "2026-12-30":
        from .opportunity234 import analyze as opportunities
        section("Opportunity study", opportunities, opportunity, day)
    section("Pair calibration file", _pair_table, Path(__file__).parents[1] / "engine" / "summit_odds_pair.json", day)
    section("5-minute option forecasts", _forecasts, paper, day, start)
    section("Forecast Lab", _lab, base / "forecast_lab" / "record_summary.json", day)
    section("Engine cycles", _performance, base / "logs" / f"perf_{day}.jsonl", day)
    return out
