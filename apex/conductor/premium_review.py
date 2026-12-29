"""Review forward paper evidence. Never reads option tapes or reruns a trading rule.

python -B -m apex.conductor.premium_review YYYY-MM-DD [--data data] [--json]
"""
from collections import Counter
from datetime import date, datetime
from pathlib import Path
import json

from .evolution_evidence import IST, _journal, _number, _rows
from .evolution_sr import _booked, _checked, _fees, _fresh, _paise, _read

MODES = {"expansion": "Premium", "continuation": "With confirmation", "protection": "With protection"}
BAD = (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError, AttributeError, ZeroDivisionError)


def _decisions(path, day):
    candidates, marks, coverage, groups = {}, {}, Counter(), {}
    end, at, prior, total, valid, ready = None, 0, 0, 0, 0, 0
    for row in _rows(path, limit=64, maximum=90000, require_newline=True):
        t = row["at"]
        _checked(not end and row["v"] == 1 and row["day"] == day and _number(t) and t >= at and
                 datetime.fromtimestamp(t, IST).date().isoformat() == day)
        at = t
        kind = row["kind"]
        if kind == "interval":
            state = row["state"]
            _checked(isinstance(state, str) and len(state) <= 48 and
                     type(row["count"]) is int and row["count"] > 0 and
                     type(row["valid"]) is int and type(row["ready"]) is int and
                     0 <= row["ready"] <= row["valid"] <= row["count"] and
                     prior < row["first"] <= row["lastAt"] <= at and
                     int(row["first"]//60) == row["minute"] == int(row["lastAt"]//60))
            prior = row["lastAt"]
            coverage[state] += row["count"]
            total += row["count"]
            valid += row["valid"]
            ready += row["ready"]
        elif kind == "break":
            c = row["candidate"]
            _checked(t not in candidates and c["signal"] == t and c["at"] == t and c["rr"] in ("CE", "PE") and
                     c["key"] == f'NIFTY|OPT|{c["expiry"]}|{c["strike"]}|{c["rr"]}' and
                     (c["fut"] - c["boundary"])*(1 if c["rr"] == "CE" else -1) > 0)
            e = c["econ"]
            if "ask" in e:
                _checked(all(type(v) is int and v > 0 for v in [c["lot"], c["slice"], e["qty"]]) and
                         e["qty"] % c["lot"] == 0 and _number(e["ask"]) and e["ask"] > 0 and
                         _paise(e["buyFee"]) == _booked(_fees(e["qty"], e["ask"], True, c["slice"])))
            if not e["why"]:
                _checked(e["low"] <= e["mid"] <= e["high"] and e["mid"] > 0 and e["stableIV"] > 0)
            candidates[t] = c
            state = row["live"]["state"]
            gate = "unpriced" if "ask" not in e else "premium failed" if e["why"] else (
                "confirmation failed" if c["confirm"]["reason"] else "passed both")
            c["bucket"] = gate
            c["pair"] = state
            groups.setdefault(gate, Counter())["breaks"] += 1
        elif kind == "mark":
            sig, horizon = row["signal"], row["horizon"]
            c = candidates[sig]
            e = c["econ"]
            _checked(horizon in (60, 180) and (sig, horizon) not in marks and row["key"] == c["key"]
                     and row["qty"] == e["qty"])
            net, bid = row["net"], row["bid"]
            if net is None:
                _checked(bid is None and row["reason"])
            else:
                _checked(_number(bid) and bid > 0 and sig+horizon <= t <= sig+horizon+3 and
                         _paise(net) == _booked((bid-e["ask"])*e["qty"]-e["buyFee"]-
                                                _fees(e["qty"], bid, False, c["slice"])))
            marks[sig, horizon] = net
        elif kind == "end":
            _checked(row["breaks"] == len(candidates) and row["seen"] >= total)
            end = row
        else:
            raise ValueError("unrecognized premium evidence")
    unknown = 0
    for sig, c in candidates.items():
        for horizon in (60, 180):
            n = marks.get((sig, horizon))
            label = "missing" if n is None else "positive" if n > 0 else "negative" if n < 0 else "flat"
            groups[c["bucket"]][f"{horizon}s_{label}"] += 1
            unknown += int(n is None)
    return candidates, dict(breaks=len(candidates), missing_marks=unknown, groups=groups,
                            observed_publications=total, valid_futures=valid, ready=ready,
                            states=coverage, end=at if end else None,
                            complete=bool(end and end["seen"] == total),
                            by_pair_state=Counter(c["pair"] for c in candidates.values()))


def _book(path, day, name, candidates, live):
    b = _read(path, day, name)
    counts, seen, phase = Counter(), set(), None
    overlap = gave_back = peak_loss = 0
    for row in _rows(path, limit=64, maximum=25000, require_newline=True):
        for ev in row["events"]:
            k, at = ev["kind"], ev["at"]
            if k == "end":
                continue
            if k == "armed":
                _checked(phase is None and ev["signal"] == at)
                phase, sig, key = "armed", at, ev["key"]
            elif k == "skipped":
                r = ev["signal"]
                _checked(r and ev["reason"] and (phase is None and r["signal"] == at or
                         phase in ("armed", "confirmed") and r["signal"] == sig and r["key"] == key))
                phase, sig, key = None, r["signal"], r["key"]
                counts[ev["reason"][:120]] += 1
            elif k == "confirmed":
                _checked(phase == "armed" and ev["signal"] == sig and ev["key"] == key and
                         sig < at <= sig+15 and _fresh(ev, "confirm", sig, at) and ev["confirmBid"] > ev["ask"] and
                         (ev["confirmFut"]-ev["fut"])*ev["score"] > 0)
                phase, confirmed = "confirmed", at
            elif k == "bought":
                p = ev["position"]
                e = p["test"]["econ"]
                _checked(phase == "confirmed" and p["confirmation"] == confirmed and
                         p["trigger"] == sig and confirmed < at <= confirmed+5 and key == p["key"] and
                         not p["test"]["why"] and not e["why"] and e["ask"] == p["entry"] and
                         e["qty"] == p["qty"] and e["mid"] > 0 and e["stableIV"] > 0 and
                         (name == "expansion" or not p["test"]["confirm"]["reason"]))
                phase = "bought"
            elif k == "sell trigger":
                _checked(phase == "bought" and ev["key"] == key)
                phase, sold_at, reason = "selling", at, ev["reason"]
            elif k == "sold":
                p = ev["trade"]
                _checked(phase == "selling" and p["sellTrigger"] == sold_at and p["reason"] == reason)
                phase = None
                if live is not None:
                    overlap += int(bool(p.get("liveConflict")) or any(
                        l["filled_at"] < at and (l["exit"] is None or l["exit"] > p["t_in"])
                        for l in live.values()))
                if _number(p["peak"]) and p["peak"] > 0:
                    peak_loss += int(p["net"] < 0)
                    gave_back += max(0, _paise(p["peak"])-_paise(p["net"]))
            if k == "armed" or k == "skipped" and sig == at:
                _checked(sig not in seen and (candidates is None or candidates[sig]["key"] == key))
                seen.add(sig)
    _checked(len(seen) == b["signals"])
    obs = b["observer"]
    gaps = {k: obs.get(k, 0) for k in ("gapCount", "publicationGaps", "guardCount", "restarts", "rejected")}
    if any(gaps.values()):
        b["warnings"].append("incomplete market coverage")
    b.update(overlaps=overlap if live is not None else None, peak_to_loss=peak_loss,
             giveback_rs=gave_back/100, reasons=dict(counts.most_common(20)), gaps=gaps)
    return b


def exit_pairs(before, after):
    """Only compare the same paid contract, quantity and entry instant."""
    if not before or not after or not before["build"] or not all(
            before[k] == after[k] for k in ("observer", "start", "build", "policy")):
        return None
    def index(book):
        entries = {(r["key"], r["trigger"], r["t_in"], r["entry"], r["qty"]): r for r in book["trades"]}
        _checked(len(entries) == len(book["trades"]))
        return entries
    a, b = index(before), index(after)
    keys = a.keys() & b.keys()
    deltas = [_paise(b[k]["net"]) - _paise(a[k]["net"]) for k in keys]
    return dict(matched=len(keys), before_only=len(a)-len(keys), after_only=len(b)-len(keys),
                helped=sum(d>0 for d in deltas), hurt=sum(d<0 for d in deltas),
                gain_rs=sum(max(d,0) for d in deltas)/100, cost_rs=-sum(min(d,0) for d in deltas)/100,
                delta_rs=sum(deltas)/100, avoided_losses=sum(a[k]["net"] < 0 <= b[k]["net"] for k in keys),
                lost_winners=sum(a[k]["net"] > 0 >= b[k]["net"] for k in keys),
                provisional=not (before["settled"] and after["settled"]))


def review(base, day, live=None):
    _checked(date.fromisoformat(day).isoformat() == day)
    folder = Path(base)/"evidence"
    issues, books, diffs = [], {}, {}
    if live is None:
        issues.append("Pair overlap unknown · no verified conductor journal")
    try:
        candidates, d = _decisions(folder/f"premium-decisions-{day}.jsonl", day)
        if not d["complete"]:
            issues.append("Premium observation intervals incomplete")
    except BAD:
        candidates, d = None, None
        issues.append("Premium opportunity journal missing or inconsistent")
    for name, label in MODES.items():
        try:
            b = _book(folder/f"premium-{name}-{day}.jsonl", day, name, candidates, live)
            if not d or not d["complete"] or not d["ready"] or d["end"] != b["observer"]["lastAt"] or (
                    d["observed_publications"] != b["observer"]["publications"]):
                b["warnings"].append("opportunity coverage unverified")
            if b["warnings"] or not b["settled"]:
                b.update(settled=False, reported_net=None)
                issues.append(label+" · provisional closes only")
            books[name] = b
        except BAD:
            issues.append(label+" · missing or inconsistent paper journal")
    for left, right in (("expansion", "continuation"), ("continuation", "protection")):
        a, b = books.get(left), books.get(right)
        if a and b and a["build"] and a["settled"] and b["settled"] and all(
                a[k] == b[k] for k in ("build", "policy", "observer", "start")):
            diffs[right] = round(b["reported_net"]-a["reported_net"], 2)
    matched = exit_pairs(books.get("continuation"), books.get("protection"))
    # Match the full ledger before bounding the saved per-trade detail.
    for book in books.values():
        book["trades"] = book["trades"][-10:]
    return dict(books=books, opportunities=d, step_delta_rs=diffs, exit_pairs=matched, issues=issues)


def present(report):
    d = report["opportunities"]
    if d:
        yield ("Range breaks", str(d["breaks"]), f'{d["ready"]:,}/{d["observed_publications"]:,} publications ready. '
               f'{d["missing_marks"]} missing 60/180s marks. '
               'Immediate ask to later bid on starting cash, after charges. Diagnostic only.')
        for label, g in d["groups"].items():
            yield ("Breaks · "+label, str(g["breaks"]), " · ".join(
                f'{h}s {g.get(str(h)+"s_negative", 0)} negative / {g.get(str(h)+"s_positive", 0)} positive / '
                f'{g.get(str(h)+"s_missing", 0)} missing' for h in (60, 180)))
    for name, label in MODES.items():
        b = report["books"].get(name)
        if b is None:
            yield label, "No verified ledger", "Excluded from comparisons."
            continue
        delta = report["step_delta_rs"].get(name)
        msg = f' · versus previous stage ₹{delta:+,.2f}' if delta is not None else ""
        yield (label+" · paper", f'{b["losses"]} lost / {b["wins"]} won · ₹{b["observed_sold_rs"]:+,.2f}',
               ("Settled" if b["settled"] else "Provisional")+f' · fees ₹{b["fees_rs"]:,.2f} · '
               f'{b["peak_to_loss"]} positive to loss · {b["skipped"]} skips · '
               f'pair overlaps {b["overlaps"] if b["overlaps"] is not None else "unknown"}'+msg)
    m = report["exit_pairs"]
    if m:
        prefix = "Provisional · " if m["provisional"] else ""
        unmatched = f'{m["before_only"]} unmatched without and {m["after_only"]} with protection.'
        yield ("Protection · identical entries", f'{m["matched"]} matched',
               prefix+(f'{m["hurt"]} worse by ₹{m["cost_rs"]:,.2f} in total · '
                       f'{m["helped"]} better by ₹{m["gain_rs"]:,.2f} · '
                       f'{m["lost_winners"]} winners lost · {m["avoided_losses"]} losses avoided. '
                       if m["matched"] else "No comparable exits. ")+unmatched)


def compact(report):
    """Store only paired checks and results in the sealed daily record."""
    books = report["books"]
    if set(books) != set(MODES):
        return {"paired": False}
    a = books["expansion"]
    if not a["build"] or not all(b["ended"] and all(
            b[k] == a[k] for k in ("observer", "build", "start", "policy")) for b in books.values()):
        return {"paired": False}
    d = report["opportunities"]
    if not d or not d["complete"] or not d["ready"] or d["observed_publications"] != a["observer"]["publications"]:
        return {"paired": False}
    return dict(paired=True, build=a["build"], policy=a["policy"],
                clean=len(report["step_delta_rs"]) == 2,
                daily={name:{k:b[k] for k in ("observed_sold_rs","losses","closes","peak_to_loss","overlaps")}
                       for name,b in books.items()})


def history(days):
    """Matched days only. Present the excluded count and never pool the accounts."""
    current = days[-1].get("premium_forward")
    if not current:
        return []
    span = [d.get("premium_forward") or {} for d in days[-20:] if d["day"] >= "2026-12-30"]
    matched = [d for d in span if current["paired"] and d.get("paired") and
               d["build"] == current["build"] and d["policy"] == current["policy"]]
    clean = sum(d["clean"] for d in matched)
    result = [dict(label="Premium experiments · paired days", value=f"{len(matched)}/{len(span)}",
                   note=f"{clean} clean. Others include partial observations. Same build and settings only. "
                        "Missing or unfinished days excluded. No automatic promotion.")]
    if not matched:
        return result
    for name, label in MODES.items():
        rows = [d["daily"][name] for d in matched]
        net = sum(_paise(r["observed_sold_rs"]) for r in rows)/100
        losses = sum(r["losses"] for r in rows)
        closes = sum(r["closes"] for r in rows)
        flips = sum(r["peak_to_loss"] for r in rows)
        red = sum(r["observed_sold_rs"] < 0 for r in rows)
        conflicts = sum(r["overlaps"] for r in rows) if all(r["overlaps"] is not None for r in rows) else "unknown"
        result.append(dict(label=label+" · matched paper days", value=f"{losses} losses / {closes} closes",
                           note=f"{red} losing days · {flips} positive to loss · pair overlaps {conflicts} · "
                                f"observed sum ₹{net:+,.2f} after charges. Daily reset, no compounding."))
    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=date.fromisoformat)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    day = args.day.isoformat()
    source = dict(issues=[], detail={}, metrics=[])
    try:
        start = datetime.combine(args.day, datetime.min.time(), tzinfo=IST).timestamp()
        live = _journal(args.data/"paper"/f"conductor_{day}.jsonl", start, source)
    except BAD:
        live = None
    result = review(args.data, day, live)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False))
    else:
        for line in present(result):
            print(" · ".join(line))
        for issue in result["issues"]:
            print(issue)


if __name__ == "__main__":
    main()
