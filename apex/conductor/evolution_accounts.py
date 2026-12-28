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
from statistics import median

from apex import book_names


_LEAD = "conductor"
_REQUIRED = (_LEAD, "conductor_y23", "conductor_pp", "conductor_p4", "conductor_pl",
             "conductor_pf", "conductor_fd")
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
                         "sampled_peak_losses sweep_samples estimated max_gap_s blackout_rows").split(), 0)
    row.update(valid=False, reasons=[], net_rs=None, end_capital=None, coverage_issues=[])
    return row


def _journal(path, day, row):
    """Pair entries and exits in recorded order. No nearest-time joins or repairs."""
    reasons = set()
    closed, held, first, prev = [], None, None, None
    low = datetime.fromisoformat(day).replace(tzinfo=_IST).timestamp()
    begin, end = low + 9*3600 + 25*60, low + 15*3600 + 40*60
    for o in _lines(path, 12 * _MB):
        if not o or not isinstance(o.get("event"), str) or not _num(o.get("t")):
            row["bad_lines"] += 1
            continue
        at = o["t"]
        if (not low <= at < low + 86400 or
                datetime.fromtimestamp(at, _IST).strftime("%H:%M:%S") != o.get("time")):
            reasons.add("Wrong journal date or clock")
        if o["event"] == "flat" and "blackout" in str(o.get("why") or ""):
            # Written once a minute while the feed is dead. It proves the engine was alive, not
            # that prices were seen, so it is no witness of coverage: the gap below keeps growing.
            row["blackout_rows"] += int(begin <= at <= end)
            continue
        # A takeover can write its original owner signal *after* the preceding
        # exit. Only the booked entry/exit sequence defines the cash path.
        if prev is not None:
            row["max_gap_s"] = max(row["max_gap_s"], round(min(end, at) - max(begin, prev), 3))
        first, prev = at if first is None else min(first, at), max(prev or at, at)
        if o["event"] == "rule_block":
            row.setdefault("_blocks", []).append((o.get("book"), o.get("key"), o.get("trigger"),
                                                   str(o.get("why") or "Reason unavailable")[:120]))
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
    row["still_open"] += int(held is not None)
    # Boundary witnesses for the comparison, never restrictions on trading.
    if first is None or first > begin or prev < end:
        reasons.add("Session boundaries incomplete")
    if row["max_gap_s"] > 180:
        # Three normal journal periods without a witness. Cash can reconcile
        # through an outage even though the day is unsafe to compare.
        row["coverage_issues"].append(f'Journal gap {row["max_gap_s"]:.1f}s')
    if row["blackout_rows"] > 3:
        row["coverage_issues"].append(f'Feed blackout about {row["blackout_rows"]} min')
    if row["bad_lines"]:
        reasons.add("Unreadable journal rows")
    return closed, reasons


def _priced(t, cash):
    """Validate the actual transaction amounts. The exit fee is rounded for storage."""
    if not all(_num(t.get(k)) for k in ("fill_entry", "fill_exit", "fees_rs", "net_rs",
                                          "t_in", "t_out", "capital_after", "qty")):
        return False
    q, paid, sold = t["qty"], t["fill_entry"], t["fill_exit"]
    return (type(q) is int and q > 0 and min(paid, sold) > 0 and t["fees_rs"] >= 0
            and paid*q <= cash + .005 and t["t_in"] <= t["t_out"]
            and _eq(q*(sold-paid)-t["fees_rs"], t["net_rs"], .01001)
            and _eq(cash + t["net_rs"], t["capital_after"]))


def _same_fill(en, ex, t):
    return (isinstance(t.get("key"), str) and t["key"] and isinstance(t.get("src"), str)
            and t["src"] and t.get("true_fill") is True
            and not any(t.get(k) for k in ("unpriced", "unresolved", "stale_exit", "adjustment"))
            and en.get("key") == ex.get("key") == t["key"]
            and en.get("book") == ex.get("book") == t["src"]
            and en["t"] == t["t_in"] and ex["t"] == t["t_out"]
            and en["time"] == t.get("time_in") and ex["time"] == t.get("time_out")
            and type(t.get("lots")) is int and t["lots"] > 0 and t["qty"] % t["lots"] == 0
            and _eq(en.get("lots"), t.get("lots")) and _eq(en.get("entry"), t.get("entry"))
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
                       blackout_rows=row["blackout_rows"],
                       unpriced_legs=row["unpriced_legs"], max_gap_s=row["max_gap_s"],
                       coverage_issues=row["coverage_issues"])
        return invalid, []
    row.update(valid=True, trades=len(trades), net_rs=round(cash-_CASH, 2), end_capital=cash,
               runner_net_rs=round(row["runner_net_rs"], 2), touch_notional_rs=round(row["touch_notional_rs"], 2),
               giveback_rs=round(peak-cash, 2), worst_trade_rs=worst or 0.0,
               estimated=len(trades)-row["full_depth_trades"])
    return row, [dict(t, sampled_bid=held["peak_bid"], journal_trigger=held["entry"].get("trigger"))
                 for t, (held, _) in zip(trades, closed)]


def _refusal_evidence(accounts, paths, selected):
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
        for source, key, when, reason in blocks:
            valid = _num(when) and all(isinstance(v,str) and v for v in (source, key))
            if valid and (source, key, when) in seen:
                continue
            if valid:
                seen.add((source, key, when))
            outcomes = [net for peer, net in peers[source, key, when] if peer != name] if valid else []
            classification = ("unknown" if not outcomes else "won" if min(outcomes) > 0 else
                              "lost" if max(outcomes) < 0 else "mixed")
            grouped[reason][classification] += 1
        for reason, counts in grouped.items():
            totals.append(dict(account=name, reason=reason, total=sum(counts.values()),
                               **{k: counts[k] for k in ("won", "lost", "mixed", "unknown")}))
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


def _leaks(lead):
    """Where the live account's money went today, from its own booked trades. Rupees, positive = cost."""
    buy = sum((t["fill_entry"] - t["entry"]) * t["qty"] for t in lead if _num(t.get("entry")))
    sell = sum((t["exit"] - t["fill_exit"]) * t["qty"] for t in lead if _num(t.get("exit")))
    return dict(entry_rs=round(buy, 2), exit_rs=round(sell, 2),
                charges_rs=round(sum(t["fees_rs"] for t in lead), 2),
                losers_rs=round(-sum(t["net_rs"] for t in lead if t["net_rs"] < 0), 2),
                far_buys=sum(_num(t.get("entry")) and t["entry"] > 0 and t["fill_entry"] >= 1.01 * t["entry"] for t in lead))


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


def _opportunities(paths, lead, cases):
    """External fills outside lead positions. Never assume concurrent orders could all fit."""
    starts = [t["t_in"] for t in lead]
    groups = defaultdict(list)
    for name, trades in paths.items():
        if name == _LEAD:
            continue
        for t in trades:
            i = bisect_right(starts, t["t_in"]) - 1
            if i < 0 or lead[i]["t_out"] < t["t_in"]:
                # One market moment, not one account: the same signal copied by thirty accounts,
                # or the same move bought on three strikes, is a single observation.
                groups[t["key"].split("|")[-1], int(t["t_in"] // 300)].append((name, t))
    pct = lambda t: 100.0 * t["net_rs"] / (t["qty"] * t["fill_entry"])
    middle = lambda g: median(pct(t) for _, t in g)
    winners = [g for g in groups.values() if middle(g) > 0]
    losers = [g for g in groups.values() if middle(g) < 0]
    medians = sorted(middle(g) for g in groups.values())
    for subset, direction in ((winners, 1), (losers, -1)):
        # Keep one actual account example per moment: the middle result, including losses.
        examples = [sorted(group, key=lambda a: pct(a[1]))[len(group) // 2] for group in subset]
        for name, t in sorted(examples, key=lambda a: -direction*a[1]["net_rs"])[:3]:
            kind = "Other runner" if _runner(t) else "Other account"
            cases.append(_case(kind, f'Other · {_title(t)}',
                               f'{_short(name)} booked this result outside lead holds. {_basis(t)} '
                               'Overlaps, pending orders and available cash may differ.', t["net_rs"]))
    return dict(rows=sum(map(len, groups.values())), distinct=len(groups), positive=len(winners),
                negative=len(losers), other=len(groups)-len(winners)-len(losers),
                sources=len({t["src"] for g in groups.values() for _, t in g}),
                median_pct=round(median(medians), 2) if medians else None)


def _lead_cases(lead, accounts, paths, cases, participants):
    others = {n: {_identity(t): t for t in paths[n]} for n in participants if n != _LEAD and accounts[n]["valid"]}
    # Retain the full breakdown for the usual small account. Bound the page
    # even if a future account trades hundreds of times or journals are damaged.
    selected = lead
    if len(lead) > 18:
        selected = sorted(lead, key=lambda t: (not (_runner(t) or (
                          t["net_rs"] < 0 and (t["sampled_bid"] or 0) >= 1.05*t["fill_entry"])),
                          -abs(t["net_rs"])))[:18]
    for t in selected:
        slip = (t["fill_entry"] - t["entry"]) * t["qty"]
        kind = "Loss" if t["net_rs"] < 0 else "Win" if t["net_rs"] > 0 else "Flat"
        details = [_basis(t), f'Entry price difference vs rule {slip:+,.2f} rupees on {t["qty"]} units. '
                   f'Closed {t["time_out"]} · {str(t.get("reason", ""))[:100]}.']
        if _runner(t):
            kind = "Runner"
            missing = [_short(n) for n, book in others.items() if _identity(t) not in book]
            smaller = [_short(n) for n, book in others.items() if _identity(t) in book and not _runner(book[_identity(t)])]
            details.append("Lead net reached at least 20% of premium paid.")
            if missing:
                details.append(f'No exact entry in {", ".join(missing)}.')
            if smaller:
                details.append(f'Below 20% in {", ".join(smaller)}.')
        if t["sampled_bid"] and t["sampled_bid"] >= 1.05 * t["fill_entry"] and t["net_rs"] < 0:
            kind = "Reversal"
            pct = 100 * (t["sampled_bid"] / t["fill_entry"] - 1)
            details.append(f'Highest sampled whole-order bid ₹{t["sampled_bid"]:.2f} (+{pct:.1f}% before charges).')
        cases.append(dict(_case(kind, f'Lead · {_title(t)}', ' '.join(details), t["net_rs"]),
                          identity=_identity(t), paid_rs=round(t["fill_entry"] * t["qty"], 2)))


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


def _shadow(root, day, issues, saved):
    """Read one unambiguous session for the requested day, never a newer current.txt."""
    from research.audits.doc210.rules import PROFILES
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
        issues.append(f'Shadow 24 reported {c["outages"]} feed outages. Coverage is uncertain.')
    trades = defaultdict(list)
    low = datetime.fromisoformat(day).replace(tzinfo=_IST).timestamp()
    for t in _lines(folder/"trades.jsonl", 24*_MB):
        if (not t or t.get("book") not in PROFILES or t.get("side") not in ("native", "variant")
                or not _num(t.get("t_in")) or not _num(t.get("t_out"))
                or not low <= t["t_in"] <= t["t_out"] < low+86400):
            raise ValueError("Bad shadow close")
        trades[t["book"], t["side"]].append(t)
    out = []
    for name, rule in PROFILES.items():
        b = c["books"][name]
        a, z = b["native"], b["variant"]
        control = _control_matches(saved.get(name), day, trades[name, "native"], a)
        ok = (control and b.get("rule") == rule and b.get("forecast_exit_gaps") == 0 and
              all(_shadow_cash(trades[name, side], b[side]) for side in ("native", "variant")))
        delta = round(z["net"] - a["net"], 2) if ok else None
        status = "Excluded" if not ok else "Better" if delta > 0 else "Worse" if delta < 0 else "Equal"
        extra = {}
        if ok:
            entry = lambda t: (t.get("src"), t["key"], t["t_in"])
            native = {entry(t): t for t in trades[name, "native"]}
            trial = {entry(t): t for t in trades[name, "variant"]}
            removed, added = native.keys()-trial.keys(), trial.keys()-native.keys()
            ledger = lambda side: tuple(sorted((k, t["qty"], t["net_rs"]) for k, t in side.items()))
            if not removed and not added and ledger(native) == ledger(trial):
                # The changed rule altered no trade today. That is no evidence for or against it.
                status = "No effect"
            # Why the money differs: trades the rule refused, trades taken in their place, and the
            # rest, which is the same trades at a different size because each side compounds.
            refused = round(-sum(native[k]["net_rs"] for k in removed), 2)
            replaced = round(sum(trial[k]["net_rs"] for k in added), 2)
            extra = dict(refused_rs=refused, replaced_rs=replaced, sizing_rs=round(delta - refused - replaced, 2),
                         ledger=hash((ledger(native), ledger(trial))))
            note = (f'{a["trades"]} → {z["trades"]} trades. Net ₹{a["net"]:,.2f} → ₹{z["net"]:,.2f}. '
                    f'{a["touch"]} → {z["touch"]} top-quote legs. '
                    f'{len(removed)} absent ({sum(native[k]["net_rs"]>0 for k in removed)} winners), '
                    f'{len(added)} added ({sum(trial[k]["net_rs"]<0 for k in added)} losses).')
            if status != "No effect":
                note += (f' Refused trades ₹{refused:+,.2f} · trades in their place ₹{replaced:+,.2f} · '
                         f'same trades at another size ₹{extra["sizing_rs"]:+,.2f}.')
        else:
            note = str(a.get("issue") or z.get("issue") or
                       ("Native fills differ or the final book is missing." if not control else
                        "Check forecast coverage, rule and funded ledgers."))[:180]
        out.append(dict(name=name, status=status, delta_rs=delta, note=note, **extra))
    # Books that made exactly the same trades on both sides are one observation, not several.
    first = {}
    for row in out:
        mark = row.pop("ledger", None)
        if mark is not None:
            if mark in first:
                row["same_as"] = first[mark]
            first.setdefault(mark, row["name"])
    return out


def analyze(data_dir, day, participants=()):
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
    selected = list(_REQUIRED)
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
    lead = accounts[_LEAD]
    details = {"native": native, "refusals": _refusal_evidence(accounts, paths, selected)}
    def metric(label, value, note):
        metrics.append(dict(label=label, value=str(value), note=note))
    incomplete = [n for n in names if not accounts[n]["valid"]]
    if incomplete:
        issues.append(f'{len(incomplete)} account records excluded. Check {", ".join(sorted(incomplete)[:6])}.')
    counts = Counter(r["basis"] for r in native.values())
    metric("Books recorded", len(native), f'{counts["net"]} after costs · {counts["gross"]} gross · '
           f'{counts["idle"]} without closes · {counts["unavailable"]} unavailable. Separate accounts.')
    if lead["valid"]:
        details["sources"] = _sources(paths[_LEAD])
        for n in names:
            if accounts[n]["valid"]:
                _compare(paths[_LEAD], paths[n], accounts[n])
        _lead_cases(paths[_LEAD], accounts, paths, cases, selected)
        if len(paths[_LEAD]) > len(cases):
            highlights.append("Trade details prioritise large moves, runners and reversals. Totals use all closes.")
        flat = _opportunities(paths, paths[_LEAD], cases)
        details["outside_holds"] = flat
        metric("Depth on both legs", f'{lead["full_depth_trades"]}/{lead["trades"]}',
               f'{lead["touch_legs"]} top-quote estimates across all lead buys and sales.')
        metric("Booked drawdown", f'₹{lead["max_drawdown_rs"]:,.2f}',
               f'Largest peak to trough at closes. ₹{lead["giveback_rs"]:,.2f} below the booked peak at close.')
        metric("Net runners", lead["runners"],
               f'At least 20% of premium paid. Their recorded net was ₹{lead["runner_net_rs"]:,.2f}.')
        metric("Bid up 5% then a loss", lead["sampled_peak_losses"],
               f'Bid rose at least 5% over paid before a net loss. {lead["sweep_samples"]} sampled '
               'full-size bids before fees. Peaks between samples are unknown.')
        metric("While the account was flat", f'{flat["distinct"]} moments',
               f'{flat["rows"]} fills by other accounts from {flat["sources"]} books, counted once per direction '
               f'and five minutes. {flat["positive"]} up · {flat["negative"]} down · {flat["other"]} flat. '
               + (f'Middle result {flat["median_pct"]:+.1f}% of the money used.' if flat["median_pct"] is not None else ''))
        details["leaks"] = _leaks(paths[_LEAD])
        highlights.append("Other-account trades may overlap or displace later winners. Their profits cannot be added.")
        if lead["touch_legs"]:
            issues.append("Lead net includes best-quote estimates. Full-size execution remains unverified.")
    try:
        shadow = _shadow(root, day, issues, saved)
    except _ERRORS + (ImportError, AttributeError):
        shadow = []
        issues.append("Shadow 24 records could not be verified. Differences withheld.")
    if shadow:
        statuses = Counter(s["status"] for s in shadow)
        distinct = sum("same_as" not in s for s in shadow if s["status"] != "Excluded")
        highlights.append("Shadow 24 · " + ", ".join(f"{statuses[s]} {s.lower()}" for s in
                          ("Better", "Worse", "Equal", "No effect", "Excluded") if statuses[s]) +
                          f" · {distinct} different sets of trades. 'No effect' means the changed rule altered no trade today.")
    coverage = [f'{n} · {issue}' for n in (participants or selected) for issue in accounts[n]["coverage_issues"]]
    if coverage:
        issues.append(f'{len(coverage)} account journals contain a gap over three minutes. Check coverage.')
    return dict(highlights=highlights, issues=issues, coverage_issues=coverage, metrics=metrics, cases=cases,
                accounts={n: accounts[n] for n in selected}, shadow=shadow, details=details)
