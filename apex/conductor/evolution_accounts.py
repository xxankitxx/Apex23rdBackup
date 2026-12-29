"""After-close accounting evidence. No trading imports, market access or repricing.

The paper save confirms the quantity and cash behind each dated journal. A
reconciled touch remains an estimate. Native gross books, charged accounts and
the independently funded Shadow 24 books never share a total.
"""
import json
import math
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import fmean, median

from apex import book_names
from .rounds import ROUNDS


_LEAD = ROUNDS[0]["live"]
_REQUIRED = (_LEAD, "conductor_y23", *ROUNDS[0]["challengers"])
_CASH = 100_000.0
_IST = timezone(timedelta(hours=5, minutes=30))
_MB = 1024 ** 2
_ERRORS = (ValueError, OSError, TypeError, OverflowError, KeyError, IndexError, RecursionError)


def _num(x):
    return type(x) in (int, float) and math.isfinite(x) and abs(x) < 1e13


def _eq(a, b, tolerance=.001):
    return _num(a) and _num(b) and abs(a-b) <= tolerance


def _object(path, limit):
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError("Missing or oversized record")
    with path.open("rb") as f:
        raw = f.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Oversized record")
    obj = json.loads(raw)
    if not isinstance(obj, dict):
        raise ValueError("Expected an object")
    return obj


def _lines(path, limit):
    """Bound both the file and individual rows. A damaged row invalidates the day."""
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError("Missing or oversized journal")
    with path.open("rb") as f:
        while raw := f.readline(_MB + 1):
            limit -= len(raw)
            if len(raw) > _MB or limit < 0:
                raise ValueError("Oversized journal")
            try:
                obj = json.loads(raw)
                yield obj if isinstance(obj, dict) else None
            except (ValueError, RecursionError):
                yield None


def _empty():
    row = dict.fromkeys(("trades won lost runners runner_net_rs max_drawdown_rs giveback_rs "
                         "sweep_legs touch_legs unpriced_legs matched lost_runners displaced added "
                         "full_depth_trades bad_lines still_open touch_notional_rs worst_trade_rs "
                         "sampled_peak_losses sweep_samples estimated max_gap_s blackout_rows "
                         "stale_path_rows").split(), 0)
    row.update(valid=False, reasons=[], net_rs=None, end_capital=None, coverage_issues=[],
               blackout_s=None, max_blackout_s=None)
    return row


def _journal(path, day, row):
    """Pair entries and exits in recorded order. No nearest-time joins or repairs."""
    row.update(blackout_s=0., max_blackout_s=0.)
    reasons = set()
    closed, held, first, prev = [], None, None, None
    low = datetime.fromisoformat(day).replace(tzinfo=_IST).timestamp()
    begin, end = low + 9*3600 + 25*60, low + 15*3600 + 40*60
    blackout = None

    def finish_blackout(at):
        nonlocal blackout
        if blackout is not None and at >= blackout:
            span = max(0, min(end, at) - max(begin, blackout))
            row["blackout_s"] += span
            row["max_blackout_s"] = max(row["max_blackout_s"], span)
            blackout = None

    for o in _lines(path, 12 * _MB):
        if not o or not isinstance(o.get("event"), str) or not _num(o.get("t")):
            row["bad_lines"] += 1
            continue
        at = o["t"]
        if (not low <= at < low + 86400 or
                datetime.fromtimestamp(at, _IST).strftime("%H:%M:%S") != o.get("time")):
            reasons.add("Wrong journal date or clock")
        if o["event"] == "flat" and "blackout" in str(o.get("why") or "").lower():
            # The writer emits on changes of state AND once a minute. Ten rows
            # can represent ten brief interruptions, not ten minutes offline.
            if blackout is None:
                blackout = at
            row["blackout_rows"] += int(begin <= at <= end)
            continue
        if o["event"] == "flat" and o.get("why") == "pool empty":
            if begin <= at <= end:
                reasons.add("No active source books")
            continue
        if o["event"] not in ("entry", "exit", "path", "flat", "owner", "rule_block",
                              "occupied", "lost_priority", "pending", "release", "unaffordable"):
            # Administrative events and log messages cannot bridge a gap in market activity.
            continue
        if o["event"] == "path" and (not _num(o.get("bid")) or o["bid"] <= 0 or
                ("age" in o and (not _num(o["age"]) or not 0 <= o["age"] <= 5))):
            # A stale mark on an open trade is not a fresh quote or an observable exit.
            row["stale_path_rows"] += 1
            continue
        finish_blackout(at)
        # A takeover can write its original owner signal *after* the preceding
        # exit. Only the booked entry/exit sequence defines the cash path.
        if prev is not None:
            row["max_gap_s"] = max(row["max_gap_s"], round(min(end, at) - max(begin, prev), 3))
        first, prev = at if first is None else min(first, at), max(prev or at, at)
        if o["event"] in ("rule_block", "occupied"):
            occupied = o["event"] == "occupied"
            reason = ("Holding " + _short(str(o.get("by") or "another trade")) if occupied
                      else str(o.get("why") or "Reason unavailable"))
            # Conductor._fired admits occupied attempts only on their exact trigger step.
            row.setdefault("_blocks", []).append((o.get("book"), o.get("key"),
                                                   at if occupied else o.get("trigger"), reason[:120], o["event"]))
        elif o["event"] == "entry":
            if closed and at < closed[-1][1]["t"]:
                reasons.add("Entry predates prior sale")
            if held is not None:
                row["still_open"] += 1
                reasons.add("Overlapping entries")
            held = dict(entry=o, peak_bid=None, samples=0)
        elif o["event"] == "path" and held and o.get("key") == held["entry"].get("key"):
            # These are sampled minute-level whole-size bids before charges.
            if o.get("bid_basis") == "sweep" and _num(o.get("bid")) and o["bid"] > 0:
                held["samples"] += 1
                held["peak_bid"] = max(held["peak_bid"] or 0, o["bid"])
        elif o["event"] == "exit":
            if not held:
                reasons.add("Unmatched or repeated exit")
                continue
            closed.append((held, o))
            held = None
    finish_blackout(end)
    row.update(blackout_s=round(row["blackout_s"], 3), max_blackout_s=round(row["max_blackout_s"], 3))
    row["still_open"] += int(held is not None)
    # Boundary witnesses for the comparison, never restrictions on trading.
    if first is None or first > begin or prev < end:
        reasons.add("Session boundaries incomplete")
    if row["max_gap_s"] > 180:
        # Three normal journal periods without a witness. Cash can reconcile
        # through an outage even though the day is unsafe to compare.
        row["coverage_issues"].append(f'Journal gap {row["max_gap_s"]:.1f}s')
    if row["max_blackout_s"] > 180:
        row["coverage_issues"].append(f'Continuous guard blackout about {row["max_blackout_s"]/60:g} min')
    if row["bad_lines"]:
        reasons.add("Unreadable journal rows")
    return closed, reasons


def _priced(t, cash):
    """Validate the actual transaction amounts. The exit fee is rounded for storage."""
    if not all(_num(t.get(k)) for k in ("fill_entry", "fill_exit", "fees_rs", "net_rs",
                                          "t_in", "t_out", "capital_after", "qty")):
        return False
    q, paid, sold = t["qty"], t["fill_entry"], t["fill_exit"]
    fee = t.get("buy_fee", 0)
    return (type(q) is int and q > 0 and min(paid, sold) > 0 and t["fees_rs"] >= 0
            and _num(fee) and 0 <= fee <= t["fees_rs"] + .005
            and paid*q + fee <= cash + .005 and t["t_in"] <= t["t_out"]
            and _eq(q*(sold-paid)-t["fees_rs"], t["net_rs"], .01001)
            and _eq(cash + t["net_rs"], t["capital_after"]))


def _same_fill(en, ex, t):
    return (isinstance(t.get("key"), str) and t["key"] and isinstance(t.get("src"), str)
            and t["src"] and t.get("true_fill") is True
            and not any(t.get(k) for k in ("unpriced", "unresolved", "stale_exit", "adjustment"))
            and en.get("key") == ex.get("key") == t["key"]
            and en.get("book") == ex.get("book") == t["src"]
            and en["t"] == t["t_in"] and ex["t"] == t["t_out"]
            and (t.get("trigger_t") is None or (en.get("trigger") == t["trigger_t"]
                                                and _num(t["trigger_t"]) and t["trigger_t"] <= t["t_in"]))
            and en["time"] == t.get("time_in") and ex["time"] == t.get("time_out")
            and type(t.get("lots")) is int and t["lots"] > 0 and t["qty"] % t["lots"] == 0
            and _eq(en.get("lots"), t.get("lots")) and _eq(en.get("entry"), t.get("entry"))
            and t["entry"] > 0 and _num(t.get("exit")) and t["exit"] > 0
            and _eq(ex.get("capital"), t["capital_after"])
            and all(_eq(ex.get(k), t.get(k)) for k in ("fill_entry", "fill_exit", "net_rs", "fees_rs", "exit"))
            and all(ex.get(k) == t.get(k) for k in ("fill_in", "fill_out")))


def _runner(t):
    return t["net_rs"] >= .20 * t["qty"] * t["fill_entry"] - 1e-7


def _account(paper, day, name, saved):
    row = _empty()
    journal = paper / f"{name}_{day}.jsonl"
    try:
        closed, reasons = _journal(journal, day, row)
    except _ERRORS:
        closed, reasons = [], {"Journal missing or unreadable"}
    if reasons:
        row.update(blackout_s=None, max_blackout_s=None)
    b = saved.get(name)
    if not isinstance(b, dict) or b.get("day") != day or not isinstance(b.get("trades"), list) or "pos" not in b:
        reasons.add("Final account missing, incomplete or wrong day")
        row["reasons"] = sorted(reasons)
        return row, []
    if b["pos"] is not None or b.get("pending") or b.get("owner"):
        row["still_open"] = max(1, row["still_open"])
    if row["still_open"]:
        reasons.add("Open or pending position")
    trades = b["trades"]
    if len(trades) != len(closed):
        reasons.add("Journal and save counts differ")
    cash = peak = _CASH
    worst = None
    seen = set()
    for (held, ex), t in zip(closed, trades):
        if not isinstance(t, dict) or not _priced(t, cash) or not _same_fill(held["entry"], ex, t):
            reasons.add("Fill or balance discrepancy")
            break
        if _identity(t) in seen:
            reasons.add("Repeated trade identity")
        seen.add(_identity(t))
        for basis, price in (("fill_in", "fill_entry"), ("fill_out", "fill_exit")):
            if t[basis] == "sweep":
                row["sweep_legs"] += 1
            elif t[basis] == "touch":
                row["touch_legs"] += 1
                row["touch_notional_rs"] += t[price] * t["qty"]
            else:
                row["unpriced_legs"] += 1
                reasons.add("Unpriced leg")
        net = t["net_rs"]
        row["full_depth_trades"] += int(t["fill_in"] == t["fill_out"] == "sweep")
        row["won"] += int(net > 0)
        row["lost"] += int(net < 0)
        row["sweep_samples"] += held["samples"]
        if held["peak_bid"] and held["peak_bid"] >= 1.05 * t["fill_entry"] and net < 0:
            row["sampled_peak_losses"] += 1
        if _runner(t):
            row["runners"] += 1
            row["runner_net_rs"] += net
        cash = round(cash + net, 2)
        peak = max(peak, cash)
        row["max_drawdown_rs"] = max(row["max_drawdown_rs"], round(peak-cash, 2))
        worst = min(worst, net) if worst is not None else net
    if not _eq(cash, b.get("capital")):
        reasons.add("Final cash mismatch")
    if reasons:
        invalid = _empty()
        invalid.update(reasons=sorted(reasons), bad_lines=row["bad_lines"], still_open=row["still_open"],
                       blackout_rows=row["blackout_rows"], blackout_s=row["blackout_s"],
                       max_blackout_s=row["max_blackout_s"], stale_path_rows=row["stale_path_rows"],
                       unpriced_legs=row["unpriced_legs"], max_gap_s=row["max_gap_s"],
                       coverage_issues=row["coverage_issues"])
        return invalid, []
    row.update(valid=True, trades=len(trades), net_rs=round(cash-_CASH, 2), end_capital=cash,
               runner_net_rs=round(row["runner_net_rs"], 2), touch_notional_rs=round(row["touch_notional_rs"], 2),
               giveback_rs=round(peak-cash, 2), worst_trade_rs=worst or 0.0,
               estimated=len(trades)-row["full_depth_trades"])
    return row, [dict(t, sampled_bid=held["peak_bid"], journal_trigger=held["entry"].get("trigger"))
                 for t, (held, _) in zip(trades, closed)]


def _source_returns(saved, day):
    """Source rule outcomes, gross only. Ambiguous or incomplete matches stay unknown."""
    evidence = {}
    for name, book in saved.items():
        if not isinstance(book, dict) or book.get("day") != day or not isinstance(book.get("trades"), list):
            continue
        for t in book["trades"]:
            if not isinstance(t, dict) or not isinstance(t.get("key"), str):
                continue
            trigger = t.get("trigger_t")
            if not _num(trigger) or not _num(t.get("t_in")) or trigger > t["t_in"]:
                continue
            key = name, t["key"], trigger
            if (key in evidence or t.get("adjustment") or t.get("unresolved") or t.get("gap")
                    or not _num(t.get("t_out")) or t["t_out"] < t["t_in"]
                    or not all(_num(t.get(k)) and t[k] > 0 for k in ("entry", "exit"))):
                evidence[key] = None
            else:
                evidence[key] = t["exit"] - t["entry"]
    return evidence


def _refusal_evidence(accounts, paths, selected, source_returns=None):
    """One recorded refusal, one classification. Never price an unfilled signal from a nearby print."""
    peers = defaultdict(list)
    for name in selected:
        if accounts[name]["valid"] and not accounts[name]["coverage_issues"]:
            for t in paths[name]:
                when = t.get("journal_trigger")
                if _num(when) and when <= t["t_in"]:
                    peers[t["src"], t["key"], when].append((name, t["net_rs"]))
    totals = []
    for name in selected:
        seen, grouped = set(), defaultdict(Counter)
        blocks = accounts[name].pop("_blocks", [])
        if not accounts[name]["valid"] or accounts[name]["coverage_issues"]:
            continue
        for source, key, when, reason, *category in blocks:
            kind = category[0] if category else "rule_block"
            valid = _num(when) and all(isinstance(v,str) and v for v in (source, key))
            if valid and (source, key, when) in seen:
                continue
            if valid:
                seen.add((source, key, when))
            outcomes = [net for peer, net in peers[source, key, when] if peer != name] if valid else []
            classification = ("unknown" if not outcomes else "won" if min(outcomes) > 0 else
                              "lost" if max(outcomes) < 0 else "mixed")
            counts = grouped[kind, reason]
            counts[classification] += 1
            if source_returns is not None:
                gross = source_returns.get((source, key, when)) if valid else None
                counts["source_" + ("unknown" if gross is None else "won" if gross > 0 else
                                    "lost" if gross < 0 else "flat")] += 1
        for (kind, reason), counts in grouped.items():
            net = {k: counts[k] for k in ("won", "lost", "mixed", "unknown")}
            item = dict(account=name, reason=reason, total=sum(net.values()), **net)
            if source_returns is not None:
                item.update(kind=kind, source_gross={k: counts["source_"+k] for k in ("won", "lost", "flat", "unknown")})
            totals.append(item)
    return totals


def _identity(t):
    return t["src"], t["key"], t["t_in"]


def _compare(live, alternative, row):
    base = {_identity(t): t for t in live}
    other = {_identity(t): t for t in alternative}
    shared = base.keys() & other.keys()
    lost = [t for k, t in base.items() if _runner(t) and (k not in other or not _runner(other[k]))]
    row.update(matched=len(shared), lost_runners=len(lost), displaced=len(base)-len(shared),
               added=len(other)-len(shared),
               lost_runner_net_rs=round(sum(t["net_rs"] - (other[_identity(t)]["net_rs"] if _identity(t) in other else 0)
                                            for t in lost), 2),
               shared_delta_rs=round(sum(other[k]["net_rs"] - base[k]["net_rs"] for k in shared), 2),
               added_net_rs=round(sum(t["net_rs"] for k, t in other.items() if k not in base), 2),
               displaced_net_rs=round(sum(t["net_rs"] for k, t in base.items() if k not in other), 2))


def _price_bridge(lead):
    """Every booked difference is included for reconciliation, regardless of benchmark quality."""
    gross = round(sum((t["exit"] - t["entry"]) * t["qty"] for t in lead), 2)
    buy = round(sum((t["fill_entry"] - t["entry"]) * t["qty"] for t in lead), 2)
    sell = round(sum((t["exit"] - t["fill_exit"]) * t["qty"] for t in lead), 2)
    charges = round(sum(t["fees_rs"] for t in lead), 2)
    net = round(sum(t["net_rs"] for t in lead), 2)
    return dict(rule_gross_rs=gross, entry_rs=buy, exit_rs=sell, charges_rs=charges,
                net_rs=net, rounding_rs=round(net - gross + buy + sell + charges, 2) or 0.,
                net_loss_subset_rs=round(-sum(t["net_rs"] for t in lead if t["net_rs"] < 0), 2))


def _leaks(lead, buys, sales):
    """Only in-spread prints qualify as benchmarks. A print never guarantees fillability."""
    def usable_difference(rows):
        good = [q["fill_gap_rs"] for q in rows if q["print_location"] == "inside"]
        return round(sum(good), 2) if good else None
    return dict(entry_rs=usable_difference(buys), exit_rs=usable_difference(sales),
                charges_rs=round(sum(t["fees_rs"] for t in lead), 2),
                far_buys=sum(q["far"] is True and q["print_location"] == "inside" for q in buys))


def _native(saved, day):
    """Per-book coverage. Do not turn gross native marks into after-charge money."""
    books = {}
    for name, b in sorted(saved.items()):
        if not isinstance(b, dict) or b.get("day") != day or not isinstance(b.get("trades"), list):
            books[name] = {"basis": "unavailable"}
            continue
        trades = b["trades"]
        funded = bool(trades and all(isinstance(t, dict) and t.get("true_fill") is True
                                     and _num(t.get("net_rs")) for t in trades))
        field = "net_rs" if funded else "pnl_rs"
        if not all(isinstance(t, dict) and _num(t.get(field)) for t in trades):
            books[name] = {"basis": "unavailable"}
            continue
        books[name] = dict(basis=("net" if funded else "gross") if trades else "idle",
                           trades=len(trades), result_rs=round(sum(t[field] for t in trades), 2),
                           open=b.get("pos") is not None or bool(b.get("pending") or b.get("owner")),
                           gaps=sum(bool(t.get("gap")) for t in trades))
    return books


def _case(kind, title, detail, amount):
    return dict(kind=kind, title=title, detail=detail, impact_rs=round(amount, 2))


def _short(name):
    return book_names.short(name) or name


def _title(t):
    parts = t["key"].split("|")
    side = {"CE": "CALL", "PE": "PUT"}.get(parts[-1], "")
    option = f"{parts[-2]} {side}" if side and len(parts) >= 2 else "option"
    return f'{t["time_in"]} · {_short(t["src"])} · {option}'


def _basis(t):
    wording = {"touch": "best quote", "sweep": "order book"}
    return f'Bought at ₹{t["fill_entry"]:.2f} ({wording[t["fill_in"]]}), sold at ₹{t["fill_exit"]:.2f} ({wording[t["fill_out"]]}).'


def _sources(trades):
    """Live closes only. Regime is stamped at entry. Later prints only label outcomes."""
    groups = {}
    for t in trades:
        regime = t.get("regime")
        regime = regime if isinstance(regime, str) and regime.strip() else "Unknown"
        name = t["src"]
        s = groups.setdefault((name, regime),
                              dict(source=name, name=_short(name), regime=regime, trades=0, won=0, lost=0,
                                   runners=0, net_rs=0., non_movers=0, peak_known=0,
                                   calls=0, puts=0, full_depth_trades=0))
        side = t["key"].split("|")[-1]
        s["calls"] += int(side == "CE")
        s["puts"] += int(side == "PE")
        s["trades"] += 1
        s["won"] += int(t["net_rs"] > 0)
        s["lost"] += int(t["net_rs"] < 0)
        s["runners"] += int(_runner(t))
        s["net_rs"] = round(s["net_rs"] + t["net_rs"], 2)
        s["full_depth_trades"] += int(t["fill_in"] == t["fill_out"] == "sweep")
        if _num(t.get("best_prem")) and t["best_prem"] > 0 and t["t_out"] - t["t_in"] >= 60:
            s["peak_known"] += 1
            s["non_movers"] += int(max(t["entry"], t["best_prem"], t["exit"]) <= t["fill_entry"])
    return list(groups.values())


def _signal(t):
    trigger = t.get("journal_trigger")
    if _num(trigger) and 0 < trigger <= t["t_in"]:
        return t.get("src"), t.get("key"), "trigger", trigger
    return t.get("src"), t.get("key"), "fill", t["t_in"]


def _outcome(t):
    return (t["t_in"], t["t_out"], t.get("fill_entry"), t.get("fill_exit"), t.get("qty"), t["net_rs"])


def _idle_measure(paths, accounts, participants, evidence=None):
    """Mean per distinct trigger of median returns on pre-trade capital.

    Preserve each account's own contribution, including inactivity. The three
    pair-derived challengers need not be active for another book's hold to count.
    Missing records remain unknown. Equal timestamps are not evidence of free cash.
    """
    if (len(participants) != 6 or len(set(participants)) != 6 or any(
            not accounts[n]["valid"] or accounts[n]["coverage_issues"] for n in participants)):
        return None, {}
    lead = paths[participants[0]]
    starts = [t["t_in"] for t in lead]
    values, signals = {}, defaultdict(dict)
    for n in participants[1:]:
        cash, count, pct = _CASH, 0, 0.0
        for trade in paths[n]:
            i = bisect_right(starts, trade["t_out"]) - 1
            signal = _signal(trade)
            if signal[2] == "trigger" and (i < 0 or lead[i]["t_out"] < signal[-1]):
                ret = 100.0 * trade["net_rs"] / cash
                signals[signal][_outcome(trade), cash] = ret
                pct += ret
                count += 1
            cash = trade["capital_after"]
        values[n] = dict(pct=round(pct, 8), included=count)
    centers = {k: median(group.values()) for k, group in signals.items()}
    if evidence is not None:
        for (source, key, _, trigger), center in centers.items():
            evidence.append(dict(source=source, contract=key, trigger=trigger,
                                 median_pct=round(center, 8), outcomes=len(signals[source, key, "trigger", trigger])))
    result = fmean(centers.values()) if centers else None
    return (round(result, 8) if result is not None else None), values


def _opportunities(paths, lead, cases, lead_name=_LEAD):
    """External fills outside lead positions. Never assume concurrent orders could all fit."""
    starts = [t["t_in"] for t in lead]
    groups = []
    pct = lambda t: 100.0 * t["net_rs"] / (t["qty"] * t["fill_entry"])
    signals = defaultdict(dict)
    count, sources = 0, set()
    for name, trades in paths.items():
        if name == lead_name:
            continue
        for t in trades:
            i = bisect_right(starts, t["t_in"]) - 1
            if i < 0 or lead[i]["t_out"] < t["t_in"]:
                count += 1
                sources.add(t["src"])
                signals[_signal(t)].setdefault(_outcome(t), (name, t))
    for outcomes in signals.values():
        groups.append([(pct(t), name, t) for name, t in outcomes.values()])
    middle = lambda g: median(value for value, _, _ in g)
    winners = [g for g in groups if middle(g) > 0]
    losers = [g for g in groups if middle(g) < 0]
    medians = sorted(middle(g) for g in groups)
    for subset, direction in ((winners, 1), (losers, -1)):
        # Keep actual, sign-consistent examples. The median need not be an obtainable result.
        examples = []
        for group in subset:
            center = middle(group)
            choices = [(name, t) for _, name, t in group if direction * t["net_rs"] > 0]
            if choices:
                examples.append(min(choices, key=lambda pair: (abs(pct(pair[1])-center), pair[0])))
        for name, t in sorted(examples, key=lambda a: -direction*a[1]["net_rs"])[:3]:
            kind = "Other runner" if _runner(t) else "Other account"
            cases.append(dict(_case(kind, f'Other · {_title(t)}',
                                    f'{_short(name)} bought while live was flat. {_basis(t)} '
                                    'Overlaps, pending orders and available cash may differ.', t["net_rs"]),
                              peer_sensitive=True))
    return dict(rows=count, distinct=len(groups), positive=len(winners),
                negative=len(losers), other=len(groups)-len(winners)-len(losers),
                sources=len(sources), fill_time_only=sum(s[2] == "fill" for s in signals),
                median_pct=round(median(medians), 2) if medians else None)


def _quote(t, name, kind):
    """Compare the recorded print, quote and fill. Never infer top size from depth."""
    buy = kind == "buy"
    side, leg = ("entry", "in") if buy else ("exit", "out")
    stamp, price, basis = t["t_"+leg], t[side], t["fill_"+leg]
    fill = t["fill_"+side]
    obs = t.get("live_"+kind)
    bid, ask = t.get(side+"_bid"), t.get(side+"_ask")
    verified = obs is None
    if obs is None:
        obs = {}
    elif (isinstance(obs, dict) and obs.get("kind") == kind and obs.get("book") == name
          and obs.get("key") == t["key"] and obs.get("tin") == t["t_in"]
          and obs.get("t") == stamp and not obs.get("error")):
        verified = all(q is None or k not in obs or _eq(q, obs[k]) for k, q in (("ask", ask), ("bid", bid)))
        bid, ask = obs.get("bid", bid), obs.get("ask", ask)
    bid = bid if _num(bid) and bid > 0 else None
    ask = ask if _num(ask) and ask > 0 else None
    touch = ask if buy else bid
    if (not verified or touch is None or (bid and ask and bid > ask)
            or (basis == "touch" and not _eq(touch, fill))):
        obs, bid, ask, touch = {}, None, None, None

    def age(value):
        return round(value, 4) if _num(value) and value >= 0 else None
    # A late owner sale rewrites t_out to the source time after closing.
    # Its observer clock, if present, is from the later step.
    print_age = None if not buy and t.get("late_source_exit") else age(t.get("trade_age_"+leg))
    quote_age = age(obs.get("age", t.get("fill_in_age" if buy else "exit_quote_age"))) if touch else None
    size = obs.get("top_qty")
    size = size if type(size) is int and size > 0 else None
    price = price if _num(price) and price > 0 else None
    position = ("unknown" if not (bid and ask and price) else "below_bid" if price < bid else
                "above_ask" if price > ask else "inside")
    sign = 1 if buy else -1
    gap = sign*100*(touch/price-1) if touch and price else None
    # recv_ns is a row receipt stamp. It does not certify that every component
    # was refreshed, or identify the exchange clock for either quote side.
    receipt = obs.get("quote_ns")
    return dict(time=t["time_"+leg], book=t["src"], contract=t["key"], print=price, ask=ask, bid=bid,
                print_location=position, print_age_s=print_age,
                print_at=round(stamp-print_age, 3) if print_age is not None else None,
                row_received_at=round(receipt/1e9, 6) if type(receipt) is int and 0 < receipt < 2**63 else None,
                quote_age_s=quote_age, depth_age_s=age(obs.get("depth_age")), top_qty=size, qty=t["qty"],
                basis=basis, short=size < t["qty"] if size else None,
                gap_pct=round(gap, 5) if gap is not None else None,
                far=gap + 1e-9 >= 1 if gap is not None else None,
                gap_rs=round(sign*(touch-price)*t["qty"], 2) if gap is not None else None,
                fill_gap_rs=round(sign*(fill-price)*t["qty"], 2) if price else None)


def _entry_quote(t, lead_name):
    return _quote(t, lead_name, "buy")


def _sale_quote(t, lead_name):
    return _quote(t, lead_name, "sell")


def _quote_summary(quotes):
    counts = Counter(q["print_location"] for q in quotes)
    counts = {k: counts[k] for k in ("inside", "below_bid", "above_ask", "unknown")}
    return dict(legs=len(quotes), sizes=sum(q["short"] is not None for q in quotes),
                short=sum(q["short"] is True for q in quotes),
                touch_sizes=sum(q["short"] is not None and q["basis"] == "touch" for q in quotes),
                touch_short=sum(q["short"] is True and q["basis"] == "touch" for q in quotes), **counts)


def _quote_note(q, side):
    def age(v):
        return "unknown" if v is None else f"{v:.3f}s"
    def money(v):
        return "unknown" if v is None else f"₹{v:.2f}"
    size = q["top_qty"] or "unknown"
    place = {"inside": "in spread", "unknown": "spread unknown",
             "above_ask": "above ask", "below_bid": "below bid"}[q["print_location"]]
    return (f'{side} · {size}/{q["qty"]} units recorded. Bid / ask {money(q["bid"])} / {money(q["ask"])}. '
            f'Rule price {money(q["print"])} ({place}). Trade / row receipt ages {age(q["print_age_s"])} / '
            f'{age(q["quote_age_s"])}.')


def _lead_cases(lead, accounts, paths, cases, participants, lead_name=_LEAD):
    others = {n: {_identity(t): t for t in paths[n]} for n in participants if n != lead_name and accounts[n]["valid"]}
    # Retain the full breakdown for the usual small account. Bound the page
    # even if a future account trades hundreds of times or journals are damaged.
    selected = lead
    if len(lead) > 18:
        selected = sorted(lead, key=lambda t: (not (_runner(t) or (
                          t["net_rs"] < 0 and (t["sampled_bid"] or 0) >= 1.05*t["fill_entry"])),
                          -abs(t["net_rs"])))[:18]
    for t in selected:
        kind = "Loss" if t["net_rs"] < 0 else "Win" if t["net_rs"] > 0 else "Flat"
        details = [_basis(t), f'Closed {t["time_out"]} · {str(t.get("reason", ""))[:100]}.',
                   _quote_note(_entry_quote(t, lead_name), "Buy · top ask"),
                   _quote_note(_sale_quote(t, lead_name), "Sale · top bid")]
        peers = []
        if _runner(t):
            kind = "Runner"
            missing = [_short(n) for n, book in others.items() if _identity(t) not in book]
            smaller = [_short(n) for n, book in others.items() if _identity(t) in book and not _runner(book[_identity(t)])]
            details.append("Lead net reached at least 20% of premium paid.")
            if missing:
                peers.append(f'No exact entry in {", ".join(missing)}.')
            if smaller:
                peers.append(f'Below 20% in {", ".join(smaller)}.')
        if t["sampled_bid"] and t["sampled_bid"] >= 1.05 * t["fill_entry"] and t["net_rs"] < 0:
            kind = "Reversal"
            pct = 100 * (t["sampled_bid"] / t["fill_entry"] - 1)
            details.append(f'Highest sampled whole-order bid ₹{t["sampled_bid"]:.2f} (+{pct:.1f}% before charges).')
        cases.append(dict(_case(kind, f'Lead · {_title(t)}', ' '.join(details), t["net_rs"]),
                          peer_detail=" ".join(peers), identity=_identity(t), paid_rs=round(t["fill_entry"] * t["qty"], 2)))


def _shadow_cash(rows, side):
    """Independently tie a Shadow 24 side to its closed-cash audit trail."""
    if (not isinstance(side, dict) or side.get("issue") or side.get("open") is not False
            or side.get("pending") is not False or side.get("trades") != len(rows)):
        return False
    cash, last = _CASH, 0
    for t in rows:
        if (not _priced(t, cash) or not _eq(t.get("capital_before"), cash) or t["t_in"] < last
                or not isinstance(t.get("key"), str)
                or any(t.get(field) not in ("sweep", "touch") for field in ("fill_in", "fill_out"))):
            return False
        cash, last = t["capital_after"], t["t_out"]
    return (_eq(cash-_CASH, side.get("net"))
            and _eq(sum(t["fees_rs"] for t in rows), side.get("fees"))
            and sum(t["net_rs"] > 0 for t in rows) == side.get("wins")
            and sum(t["net_rs"] < 0 for t in rows) == side.get("losses")
            and sum(t[field] == "touch" for t in rows for field in ("fill_in", "fill_out")) == side.get("touch"))


def _control_matches(book, day, rows, side):
    """Link funded native rows to source fills. Gross sources can have different lot counts."""
    if (not isinstance(book, dict) or book.get("day") != day or "pos" not in book
            or book["pos"] is not None or book.get("pending") or book.get("owner")
            or not isinstance(book.get("trades"), list)):
        return False
    source = book["trades"]
    if len(source) != len(rows) + side.get("unaffordable", 0):
        return False
    expected = iter(source)
    for t in rows:
        original = next((r for r in expected if isinstance(r, dict)
                         and all(r.get(k) == t.get(k) for k in ("key", "src", "t_in", "t_out", "entry", "exit"))), None)
        if original is None or bool(original.get("true_fill")) != bool(t.get("true_fill")):
            return False
        if t.get("true_fill") and any(original.get(k) != t.get(k) for k in
                                       ("qty", "fill_entry", "fill_exit", "net_rs", "fees_rs", "capital_after")):
            return False
    return True


def _shadow(root, day, issues, saved, details=None):
    """Read one unambiguous session for the requested day, never a newer current.txt."""
    from .evolution_shadow import PROFILES, attribution, decisions, distinct_checks, states, state_note
    from itertools import islice
    paths = list(islice((root/"shadow24"/day).glob("*/comparison.json"), 2))
    if len(paths) != 1:
        issues.append("Shadow 24 has multiple sessions." if paths else "No Shadow 24 archive for this day.")
        return []
    folder = paths[0].parent
    c = _object(paths[0], _MB)
    if (c.get("day") != day or c.get("session") != folder.name or c.get("status") != "Closed"
            or c.get("comparable") is not True or c.get("issues")
            or any(c.get(k) != 0 for k in ("gaps", "dropped", "packet_errors", "torn"))
            or type(c.get("sent")) is not int or c["sent"] <= 0 or c["sent"] != c.get("steps")
            or c["sent"] != c.get("consumed") or not isinstance(c.get("books"), dict)
            or set(c["books"]) != set(PROFILES)):
        issues.append("Shadow 24 session, profiles or frame counts incomplete. No differences shown.")
        return []
    if c.get("outages"):
        issues.append(f'Shadow 24 reported {c["outages"]} completed engine guard interruptions. '
                      'This counter cannot identify exchange tick loss.')
    trades = defaultdict(list)
    low = datetime.fromisoformat(day).replace(tzinfo=_IST).timestamp()
    for t in _lines(folder/"trades.jsonl", 24*_MB):
        if (not t or t.get("book") not in PROFILES or t.get("side") not in ("native", "variant")
                or not isinstance(t.get("key"), str) or not t["key"]
                or (t.get("src") is not None and not isinstance(t["src"], str))
                or not _num(t.get("t_in")) or not _num(t.get("t_out"))
                or not low <= t["t_in"] <= t["t_out"] < low+86400):
            raise ValueError("Bad shadow close")
        trades[t["book"], t["side"]].append(t)
    actions, regimes, links = None, {}, {}
    try:
        actions = decisions(_lines(folder/"decisions.jsonl", 24*_MB), c["books"], low)
    except _ERRORS:
        issues.append("Shadow 24 decision records unavailable or inconsistent. State analysis withheld.")
    out = []
    for name, rule in PROFILES.items():
        b = c["books"][name]
        a, z = b["native"], b["variant"]
        control = _control_matches(saved.get(name), day, trades[name, "native"], a)
        entry = lambda t: (t.get("src"), t["key"], t["t_in"])
        native = {entry(t): t for t in trades[name, "native"]}
        trial = {entry(t): t for t in trades[name, "variant"]}
        ok = (control and len(native) == len(trades[name, "native"]) and len(trial) == len(trades[name, "variant"])
              and b.get("rule") == rule and b.get("forecast_exit_gaps") == 0 and
              all(_shadow_cash(trades[name, side], b[side]) for side in ("native", "variant")))
        delta = round(z["net"] - a["net"], 2) if ok else None
        status = "Excluded" if not ok else "Better" if delta > 0 else "Worse" if delta < 0 else "Equal"
        extra = {"unknown": b.get("unknown"), "veto": b.get("veto"), "rule": rule}
        if ok:
            removed, added = native.keys()-trial.keys(), trial.keys()-native.keys()
            extra.update(attribution(native, trial, delta))
            if extra["ledger"][0] == extra["ledger"][1]:
                # The changed rule altered no trade today. That is no evidence for or against it.
                status = "No effect"
            note = (f'{a["trades"]} → {z["trades"]} trades. Net ₹{a["net"]:,.2f} → ₹{z["net"]:,.2f}. '
                    f'{a["touch"]} → {z["touch"]} top-quote legs. '
                    f'{len(removed)} absent (wins · {sum(native[k]["net_rs"]>0 for k in removed)}), '
                    f'{len(added)} added (losses · {sum(trial[k]["net_rs"]<0 for k in added)}).')
            if status != "No effect":
                note += (f' Accounting split · omitted originals ₹{extra["omitted_rs"]:+,.2f} · '
                         f'added ₹{extra["added_rs"]:+,.2f} · size ₹{extra["sizing_rs"]:+,.2f} · '
                         f'fills or timing ₹{extra["execution_timing_rs"]:+,.2f} · '
                         f'shared fees ₹{extra["shared_fees_rs"]:+,.2f} · rounding ₹{extra["rounding_rs"]:+,.2f}.')
        else:
            note = str(a.get("issue") or z.get("issue") or
                       ("Native fills differ or the final book is missing." if not control else
                        "Check forecast coverage, rule and funded ledgers."))[:180]
        if b.get("unknown"):
            note += f' Rule unknown on {b["unknown"]} checks. These do not veto an entry.'
        if actions is not None:
            try:
                matches = []
                regimes[name] = states(name, actions[name], saved[name]["trades"] if ok else [],
                                       native, trial, matches)
                if ok:
                    links[name] = matches
                    note += state_note(regimes[name])
            except _ERRORS:
                issues.append(f"Ambiguous decision matches for {name}. State analysis withheld.")
        out.append(dict(name=name, status=status, delta_rs=delta, note=note,
                        original_rs=a["net"] if ok else None, revised_rs=z["net"] if ok else None, **extra))
    if details is not None:
        details["shadow_regimes"] = regimes
        details["shadow_links"] = links
        details["shadow_checks"] = distinct_checks(actions) if actions is not None else None
        details["guard_interruptions"] = c.get("outages")
    # Books that made exactly the same trades on both sides are one observation, not several.
    first = {}
    for row in out:
        mark = row.pop("ledger", None)
        if mark is not None:
            if mark in first:
                row["same_as"] = first[mark]
            first.setdefault(mark, row["name"])
    return out


def _range_gate_evidence(saved, day):
    """Only the first divergent entry of otherwise identical, completed sibling books.

    A regime label alone does not establish that the range_on flag fired.
    This is sibling evidence, never a causal label for the lead account.
    """
    base, gated = saved.get("spot_dual"), saved.get("spot_dual_rg")
    if any(not isinstance(b, dict) or b.get("day") != day or "pos" not in b or b["pos"] is not None
           or b.get("pending") or b.get("owner") or not isinstance(b.get("p"), dict)
           or not isinstance(b.get("trades"), list) or not all(isinstance(t, dict) for t in b["trades"])
           for b in (base, gated)):
        return None
    if base["p"].get("range_gate") or gated["p"] != dict(base["p"], range_gate=True):
        return None
    original, filtered = base["trades"], gated["trades"]
    low = datetime.fromisoformat(day).replace(tzinfo=_IST).timestamp()
    for trades in (original, filtered):
        prior_exit = low
        for t in trades:
            if (any(not _num(t.get(k)) for k in ("trigger_t", "t_in", "t_out", "entry", "exit"))
                    or not isinstance(t.get("key"), str) or not t["key"]
                    or not prior_exit <= t["trigger_t"] <= t["t_in"] <= t["t_out"] < low+86400
                    or min(t["entry"], t["exit"]) <= 0 or t.get("unresolved")):
                return None
            prior_exit = t["t_out"]
    n = 0
    while n < min(len(original), len(filtered)):
        a, b = original[n], filtered[n]
        if any(a.get(k) != b.get(k) for k in ("trigger_t", "key", "t_in", "t_out", "entry", "exit", "gap")):
            break
        n += 1
    if n >= len(original):
        return None
    t = original[n]
    trigger, entered, key = t.get("trigger_t"), t.get("t_in"), t.get("key")
    if (not t.get("pb") or not isinstance(t.get("signal_trig"), dict)
            or t["signal_trig"].get("regime") != "RANGE"
            or (n and original[n-1]["t_out"] >= trigger)
            or any(other["trigger_t"] <= entered for other in filtered[n:])):
        return None
    return dict(contract=key, trigger=trigger, t_in=entered, prior_matches=n, hold_gap=bool(t.get("gap")),
                time=datetime.fromtimestamp(entered, _IST).strftime("%H:%M:%S"),
                source="spot_dual", gated="spot_dual_rg")


def _coverage(saved, day):
    """All recorded funded legs, even when one side lacks a usable quote."""
    sides = {"buy": [], "sale": []}
    for name, book in saved.items():
        if not isinstance(book, dict) or book.get("day") != day or not isinstance(book.get("trades"), list):
            continue
        for t in book["trades"]:
            if not isinstance(t, dict) or t.get("true_fill") is not True:
                continue
            for side, quote in (("buy", _entry_quote), ("sale", _sale_quote)):
                try:
                    row = quote(t, name)
                except _ERRORS:
                    row = dict(print_location="unknown", short=None, basis=None)
                sides[side].append(row)
    return {side: _quote_summary(rows) for side, rows in sides.items()}


def analyze(data_dir, day, participants=(), *, calibration_paths=False):
    """Summarise saved results for one date. Never infer an idle day from absence."""
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("Expected ISO trading day")
    root = Path(data_dir)
    paper = root/"paper"
    issues, metrics, cases, highlights = [], [], [], []
    try:
        saved = _object(paper/f"{day}.json", 96*_MB)
    except _ERRORS:
        saved = {}
        issues.append("Final paper save unavailable. Account comparisons withheld.")
    native = _native(saved, day)
    participants = tuple(participants)
    selected = list(_REQUIRED if len(participants) < 2 else ("conductor_y23",))
    for account in participants:
        if not isinstance(account, str) or not re.fullmatch(r"[A-Za-z0-9_]{1,64}", account):
            raise ValueError("Invalid account name")
        if account not in selected:
            selected.append(account)
    names = set(selected)
    names.update(k for k in saved if re.fullmatch(r"(?:conductor|trial)_[A-Za-z0-9_]+", k))
    accounts, paths = {}, {}
    for name in sorted(names):
        try:
            accounts[name], paths[name] = _account(paper, day, name, saved)
        except _ERRORS:
            accounts[name], paths[name] = _empty(), []
            accounts[name]["reasons"].append("Unreadable account evidence")
    lead_name = participants[0] if len(participants) >= 2 else _LEAD
    lead = accounts[lead_name]
    details = {"native": native, "refusals": _refusal_evidence(accounts, paths, selected, _source_returns(saved, day))}
    details["idle_signals"] = []
    details["idle_pct"], details["idle_accounts"] = _idle_measure(paths, accounts, participants, details["idle_signals"])
    idle = details["idle_accounts"]
    details["idle_all_accounts_median_pct"] = median(x["pct"] for x in idle.values()) if idle else None
    def metric(label, value, note, **flags):
        metrics.append(dict(label=label, value=str(value), note=note, **flags))
    gate = details["range_gate"] = _range_gate_evidence(saved, day)
    if gate:
        metric("Range gate · sibling evidence", gate["time"],
               f'Spot dual took {gate["contract"]} in RANGE. Its range-gated sibling did not. '
               f'{gate["prior_matches"]} prior trades matched. This does not establish a live refusal or its duration.'
               + (' The sibling hold has a data gap.' if gate["hold_gap"] else ''))
    coverage = details["quote_coverage"] = _coverage(saved, day)
    for name, account in accounts.items():
        if account["valid"]:
            account["quote_coverage"] = dict(buy=_quote_summary([_entry_quote(t, name) for t in paths[name]]),
                                             sale=_quote_summary([_sale_quote(t, name) for t in paths[name]]))
    buys, sales = coverage["buy"], coverage["sale"]
    if buys["legs"]:
        fd = accounts.get("conductor_fd", {}).get("quote_coverage")
        warning = ""
        if fd and any(q["sizes"] < q["legs"] for q in fd.values()):
            warning = (f' Adds fades has size for {fd["buy"]["sizes"]}/{fd["buy"]["legs"]} buys '
                       f'and {fd["sale"]["sizes"]}/{fd["sale"]["legs"]} sales. Execution cannot be verified from these sizes.')
        metric("Top size · all saved funded trades", f'{buys["sizes"]}/{buys["legs"]} buys · '
               f'{sales["sizes"]}/{sales["legs"]} sales',
               f'Buy rule prices · {buys["below_bid"]} below bid · {buys["inside"]} in spread · '
               f'{buys["above_ask"]} above ask · {buys["unknown"]} unknown. '
               'Row receipt time cannot establish bid or ask freshness or which feed lagged.' + warning)
    incomplete = [n for n in names if not accounts[n]["valid"]]
    if incomplete:
        issues.append(f'{len(incomplete)} account records excluded. Check {", ".join(sorted(incomplete)[:6])}.')
    counts = Counter(r["basis"] for r in native.values())
    metric("Books recorded", len(native), f'{counts["net"]} after costs · {counts["gross"]} gross · '
           f'{counts["idle"]} without closes · {counts["unavailable"]} unavailable. Separate accounts.')
    if lead["valid"]:
        details["sources"] = _sources(paths[lead_name])
        quotes = details["entry_quotes"] = [_entry_quote(t, lead_name) for t in paths[lead_name]]
        sales = details["sale_quotes"] = [_sale_quote(t, lead_name) for t in paths[lead_name]]
        details["price_bridge"] = _price_bridge(paths[lead_name])
        details["leaks"] = _leaks(paths[lead_name], quotes, sales)
        if quotes:
            for label, side in (("Ask at purchase", "buy"), ("Bid at sale", "sale")):
                counts = lead["quote_coverage"][side]
                metric(label, f'{counts["touch_short"]}/{counts["touch_sizes"]} top quotes short'
                       if counts["touch_sizes"] else "No top-quote size comparison",
                       f'{counts["sizes"]}/{counts["legs"]} sizes known across all fills. Rule prints · '
                       f'{counts["below_bid"]} below bid · {counts["inside"]} within spread · '
                       f'{counts["above_ask"]} above ask · {counts["unknown"]} unknown. '
                       'Only in-spread prints enter price comparisons. They do not guarantee execution.')
        if lead["blackout_rows"] or lead["stale_path_rows"]:
            metric("Guard · flat journal only", f'{lead["blackout_s"]:.1f}s observed',
                   f'Longest {lead["max_blackout_s"]:.1f}s from blackout to next journal witness. '
                   f'{lead["stale_path_rows"]} stale or missing bid marks excluded.')
        for n in names:
            if accounts[n]["valid"]:
                _compare(paths[lead_name], paths[n], accounts[n])
        _lead_cases(paths[lead_name], accounts, paths, cases, selected, lead_name)
        if len(paths[lead_name]) > len(cases):
            highlights.append("Trade details prioritise large moves, runners and reversals. Totals use all closes.")
        flat = _opportunities(paths, paths[lead_name], cases, lead_name)
        details["outside_holds"] = flat
        metric("Depth on both legs", f'{lead["full_depth_trades"]}/{lead["trades"]}',
               f'{lead["touch_legs"]} top-quote estimates across all lead buys and sales.')
        metric("Booked drawdown", f'₹{lead["max_drawdown_rs"]:,.2f}',
               f'Largest peak to trough at closes. ₹{lead["giveback_rs"]:,.2f} below the booked peak at close.')
        metric("Net runners", lead["runners"],
               f'At least 20% of premium paid. Their recorded net was ₹{lead["runner_net_rs"]:,.2f}.')
        metric("Single sampled bid up 5% before a loss", lead["sampled_peak_losses"],
               f'One gross mark suffices here. {lead["sweep_samples"]} sampled full-size bids before fees. '
               'Reversal labels require three distinct +5% net depth marks in succession.')
        metric("While the account was flat", f'{flat["distinct"]} signals',
               f'{flat["rows"]} fills from {flat["sources"]} sources. Group by source, contract and trigger '
               f'({flat["fill_time_only"]} using fill time only). {flat["positive"]} up · {flat["negative"]} down · '
               f'{flat["other"]} flat. '
               + (f'Median of distinct-outcome medians {flat["median_pct"]:+.2f}% of premium. '
                  'Holds may extend into live trades.' if flat["median_pct"] is not None else ''),
               round_sensitive=True)
        highlights.append("Other-account trades may overlap or displace later winners. Their profits cannot be added.")
        if lead["touch_legs"]:
            issues.append("Lead net includes best-quote estimates. Full-size execution remains unverified.")
    try:
        shadow = _shadow(root, day, issues, saved, details)
    except _ERRORS + (ImportError, AttributeError):
        shadow = []
        issues.append("Shadow 24 records could not be verified. Differences withheld.")
    if shadow:
        checks = details.get("shadow_checks")
        if checks:
            metric("Shadow 24 · distinct checks", f'{checks["distinct"]} from {checks["rows"]} decisions',
                   f'{checks["triggers"]} source, contract and trigger combinations. '
                   f'Count each rule once per combination. {checks["mixed"]} had conflicting decisions.',
                   round_sensitive=True)
        statuses = Counter(s["status"] for s in shadow)
        distinct = sum("same_as" not in s for s in shadow if s["status"] != "Excluded")
        highlights.append("Shadow 24 · " + ", ".join(f"{statuses[s]} {s.lower()}" for s in
                          ("Better", "Worse", "Equal", "No effect", "Excluded") if statuses[s]) +
                          f" · {distinct} different sets of trades. 'No effect' means the changed rule altered no trade today.")
    coverage = [f'{n} · {issue}' for n in (participants or selected) for issue in accounts[n]["coverage_issues"]]
    if coverage:
        affected = sum(bool(accounts[n]["coverage_issues"]) for n in (participants or selected))
        issues.append(f'Account journals with gaps over three minutes · {affected}. Check coverage.')
    result = dict(highlights=highlights, issues=issues, coverage_issues=coverage, metrics=metrics, cases=cases,
                  accounts={n: accounts[n] for n in selected}, shadow=shadow, details=details)
    if calibration_paths:
        # Private, in-memory handoff to the nightly calculation. Never put the
        # full records in details, the sealed snapshot or the dashboard.
        result["_calibration_paths"] = {n: paths[n] for n in selected}
    return result
