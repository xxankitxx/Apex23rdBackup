"""Read both independent S/R paper journals after the close, without evaluating any market state.

python -B -m apex.conductor.evolution_sr YYYY-MM-DD [--data data] [--json]
"""
from datetime import date, datetime
import json
import math
from pathlib import Path

from .evolution_evidence import IST, _clock, _number, _rows


_LABEL = {"raw": "Raw", "weighted": "Coverage-weighted"}
_COUNTS = ("publications", "gapCount", "publicationGaps", "guardCount", "restarts", "rejected")


def _checked(condition, why="invalid record"):
    if not condition:
        raise ValueError(why)


def _paise(x):
    _checked(_number(x) and abs(x*100 - round(x*100)) < .00001, "invalid booked amount")
    return round(x*100)


def _fees(qty, price, buy, size):
    # Same per-order slice and per-leg turnover as insight-research.js. Buy fee
    # is booked in paise before adding the sale fee. Match JS half-up rounding.
    value = qty*price
    return 1.18*(20*math.ceil(qty/size)+value*.0003563)+value*(.00003 if buy else .0015)


def _booked(value):
    return math.floor((value+2**-52)*100 + .5)


def _fresh(fill, side, signal, at):
    """Validate the journaled quote and depth clocks, not order-book liquidity."""
    return all(_number(stamp) and signal + .00005 < stamp <= at and at - stamp <= 3
               for stamp in (fill[side+"Quote"], fill[side+"Depth"]))


def _time(day, hhmm):
    return datetime.strptime(day+" "+hhmm, "%Y-%m-%d %H:%M").replace(tzinfo=IST).timestamp()


def _coverage(row, day, prior):
    o = row["observer"]
    t = row["account"]["at"]
    _checked(_number(o["firstAt"]) and o["firstAt"] <= t and o["lastAt"] == t and
             datetime.fromtimestamp(o["firstAt"], IST).date().isoformat() == day, "bad observer time")
    _checked(all(type(o.get(k, 0)) is int and o.get(k, 0) >= 0 for k in _COUNTS) and
             all(k in o for k in _COUNTS[:-1]) and o["publications"] > 0, "bad observer totals")
    if "rankReadings" in o or (prior and "rankReadings" in prior):
        count, last = o["rankReadings"], o.get("lastRankAt")
        _checked(type(count) is int and 0 <= count <= o["publications"] and
                 (not prior or count >= prior.get("rankReadings", 0)) and
                 ("lastRankAt" not in o or (count == 0 and last is None) or
                  (count > 0 and _number(last) and o["firstAt"] <= last <= t)),
                 "invalid ranking coverage")
    if prior:
        _checked(o["firstAt"] == prior["firstAt"] and o["close"] == prior["close"] and
                 o["publications"] > prior["publications"] and
                 all(o.get(k, 0) >= prior.get(k, 0) for k in _COUNTS), "observer totals changed backwards")
    else:
        _checked(o["firstAt"] == t and o["publications"] == 1, "missing first checkpoint")
    return o


def _read(path, day, rank):
    last = observer = opened = None
    rev = net = fees = high = fall = won = lost = sold = skipped = 0
    gross_total = 0.0
    last_event = 0
    trades = []
    strict = build = policy = None
    for row in _rows(path, limit=64, maximum=25000):
        x, events = row["account"], row["events"]
        at = x["at"]
        if last is None:
            strict = "ranking" in x or "observer" in row or rank == "weighted"
            build = row.get("gatewayBuild")
            policy = x["policy"]
        _checked(x["day"] == day and not x.get("disabled") and _number(at) and
                 datetime.fromtimestamp(at, IST).date().isoformat() == day and
                 (not last or (not last.get("ended") and x["start"] == last["start"] and at > last["at"])) and
                 (x.get("ranking") == rank if strict else "ranking" not in x and "observer" not in row) and
                 isinstance(policy, str) and policy and x["policy"] == policy and
                 isinstance(events, list) and (events or (strict and not last)) and
                 type(x["revision"]) is int and x["revision"] == rev + len(events) and
                 all(type(x[k]) is int and x[k] >= 0 for k in ("signals","closed","skipped")) and
                 _paise(x["start"]) > 0 and _paise(x["cash"]) >= 0, "account or revision mismatch")
        if strict:
            _checked(x["v"] == 1 and row.get("gatewayBuild") == build and
                     all(type(x[k]) is int and x[k] >= 0 for k in ("wins","losses")), "invalid observer totals or version")
            observer = _coverage(row, day, observer)
        for event in events:
            when, kind = event["at"], event["kind"]
            _checked(_number(when) and last_event <= when <= at and
                     datetime.fromtimestamp(when, IST).date().isoformat() == day and
                     kind in ("armed","confirmed","skipped","bought","sell trigger","sold","end") and
                     (kind != "end" or event is events[-1]), "bad event order")
            last_event = when
            if kind == "skipped":
                skipped += 1
            if kind == "bought" and strict:
                _checked(opened is None, "overlapping purchases")
                opened = event["position"]
                qty, entry, lot, size = (opened[k] for k in ("qty","entry","lot","slice"))
                _checked(all(type(n) is int and n > 0 for n in (qty,lot,size)) and qty%lot == 0 and
                         _number(entry) and entry > 0 and opened["t_in"] == when and
                         opened["trigger"] < opened["confirmation"] < when and
                         _fresh(opened,"buy",opened["confirmation"],when) and
                         _paise(opened["buyFee"]) == _booked(_fees(qty,entry,True,size)) and
                         qty*entry + opened["buyFee"] <= x["start"] + net/100 + .00001, "unfunded or invalid buy")
            if kind != "sold":
                continue
            t = event["trade"]
            _checked(all(_number(t[k]) for k in ("entry","exit","fees","net")) and
                     min(t["entry"],t["exit"]) > 0 and t["fees"] >= 0 and
                     type(t["qty"]) is int and t["qty"] > 0, "invalid sale")
            gross = t["qty"]*(t["exit"]-t["entry"])
            gross_total += gross
            if strict:
                _checked(opened and all(t[k] == opened[k] for k in
                         ("key","qty","entry","t_in","buyFee","slice","lot","trigger","confirmation","buyQuote","buyDepth")) and
                         _fresh(t,"sell",t["sellTrigger"],when) and
                         t["trigger"] < t["confirmation"] < t["t_in"] <= t["sellTrigger"] < t["t_out"] == when,
                         "unmatched sale")
                charge = t["buyFee"] + _fees(t["qty"],t["exit"],False,t["slice"])
                _checked(_booked(charge) == _paise(t["fees"]) and _booked(gross-charge) == _paise(t["net"]),
                         "sale fees or net mismatch")
                opened = None
            else:
                _checked(abs(gross-t["fees"]-t["net"]) <= .01001, "legacy sale mismatch")
            net += _paise(t["net"])
            fees += _paise(t["fees"])
            high = max(high, net)
            fall = max(fall, high-net)
            won += int(t["net"]>0)
            lost += int(t["net"]<0)
            sold += 1
            trades.append({k:t.get(k) for k in ("key","trigger","score","points","t_in","t_out",
                                                 "qty","entry","exit","fees","net","reason")})
        _checked(x["closed"] == sold and _paise(x["cash"])-_paise(x["start"]) == net and
                 bool(x.get("ended")) == bool(events and events[-1]["kind"]=="end"), "cash or sale count mismatch")
        if strict:
            pending = bool(x.get("pos") or x.get("pending") or x.get("arm"))
            _checked((x["wins"], x["losses"], x["skipped"], _paise(x["fees"])) == (won,lost,skipped,fees) and
                     bool(opened) == bool(x.get("pos")) and x["signals"] == sold + skipped + int(pending),
                     "trade totals mismatch")
        rev, last = x["revision"], x
    _checked(last is not None)
    ended = last.get("ended") is True and not any(last.get(k) for k in ("pos","pending","arm"))
    warnings = [str(last["warning"])[:240]] if last.get("warning") else []
    policy_terms = None
    if strict:
        terms = json.loads(policy)
        _checked(isinstance(terms, list) and len(terms) >= 8 and terms[0] == last["start"] and
                 all(_number(v) and v>0 for v in terms[:4]) and
                 all(isinstance(v,str) and len(v)==5 for v in terms[4:8]) and
                 terms[4] < terms[5] < terms[6] <= terms[7] and
                 terms[8:] == ([] if rank=="raw" else ["weighted"]), "policy tag mismatch")
        policy_terms = terms[:8]
        if observer["firstAt"] > _time(day,"09:15") + 5:
            warnings.append("late start · opening rankings may be incomplete")
        if at < _time(day,observer["close"])-2:
            ended = False
    if not ended:
        warnings.append("no clean end or unresolved order")
    settled = ended and not warnings
    return dict(signals=last["signals"],fills=sold+int(bool(last.get("pos"))),closes=sold,
                gross_rs=round(gross_total,2),rounding_rs=round((net+fees)/100-gross_total,2),
                skipped=last["skipped"],wins=won,losses=lost,
                flat=sold-won-lost,fees_rs=fees/100,drawdown_rs=fall/100,observed_sold_rs=net/100,
                reported_net=net/100 if settled else None,settled=settled,ended=ended,warnings=warnings,
                start=last["start"],observer=observer,build=build,policy=policy_terms,trades=trades)


def compare(data, day):
    """A missing leg never becomes a zero. Preserve booked amounts separately from coverage eligibility."""
    _checked(date.fromisoformat(day).isoformat()==day,"expected YYYY-MM-DD")
    folder = Path(data)/"evidence"
    result = dict(day=day,books={},issues=[],booked_delta_rs=None,eligible=False)
    books, issues = result["books"], result["issues"]
    for rank,label in _LABEL.items():
        path = folder / (("sr-paper-" if rank=="raw" else "sr-paper-weighted-")+day+".jsonl")
        try:
            books[rank] = _read(path,day,rank)
        except FileNotFoundError:
            issues.append(f"{label} journal unavailable")
        except (KeyError,IndexError,TypeError,AttributeError,ArithmeticError,OSError,ValueError,RecursionError):
            issues.append(f"{label} journal failed reconciliation")
        else:
            issues.extend(f"{label} · {w}" for w in books[rank]["warnings"])
    if len(books)<2:
        return result
    raw,weighted = books["raw"],books["weighted"]
    o = raw["observer"]
    if (not o or not isinstance(raw["build"],str) or not raw["build"] or
            any(raw[k]!=weighted[k] for k in ("policy","start","build","observer"))):
        issues.append("Mismatched observation coverage, starting funds, build or execution policy")
        return result
    if not raw["ended"] or not weighted["ended"]:
        return result
    if o.get("rankReadings") == 0:
        issues.append("No eligible S/R readings")
    for key, label in (("gapCount","observation breaks"),("publicationGaps","missing publication slots"),
                       ("rejected","rejected publications"),("guardCount","guard pauses"),("restarts","observer restarts")):
        if o.get(key):
            issues.append(f"{o[key]} {label}")
    result.update(booked_delta_rs=round(weighted["observed_sold_rs"]-raw["observed_sold_rs"],2),eligible=not issues)
    return result


def lines(report):
    for rank,label in _LABEL.items():
        b = report["books"].get(rank)
        if not b:
            yield label,"Unavailable","No reconciled journal."
            continue
        note = (f"{b['signals']} signals · {b['skipped']} skipped · {b['fills']} filled · {b['closes']} closed · "
                f"{b['wins']} won · {b['losses']} lost · {b['flat']} flat. Gross ₹{b['gross_rs']:+,.2f}. "
                f"Closed fees ₹{b['fees_rs']:,.2f}. "
                f"Maximum booked drawdown ₹{b['drawdown_rs']:,.2f}.")
        if b["rounding_rs"]:
            note += f" Rounding ₹{b['rounding_rs']:+,.2f}."
        if b["warnings"]:
            note += " " + ". ".join(b["warnings"])
        yield label, f"₹{b['observed_sold_rs']:+,.2f} booked after charges", note
    delta = report["booked_delta_rs"]
    value = ("Result withheld" if delta is None else
             f"₹{delta:+,.2f} after charges"+("" if report["eligible"] else " · provisional"))
    notes = ". ".join(report["issues"]) or "Matching journal coverage. One session cannot establish an edge."
    obs = [b.get("observer") for b in report["books"].values()]
    if len(obs) == 2 and obs[0] and obs[0] == obs[1] and obs[0].get("rankReadings"):
        notes = f"{obs[0]['rankReadings']:,} eligible S/R readings. " + notes
    yield "Weighted minus raw",value,notes


# The three level books of 29 Dec (apex/static/sr-level-books.js). Read apart from the pair
# above: nothing here changes compare() or lines(), and nothing here can raise.
_LEVEL_BOOKS = (("level", "sr-level-", "Buy at the level"),
                ("agree", "sr-agree-", "Level and score agree"),
                ("trap", "sr-trap-", "Failed break"))


def level_books(data, day):
    """Trades, wins, losses, net after charges and exit reasons for each level book's journal.

    A missing or damaged journal is a note on that book, never an error and never a zero result.
    """
    out = {}
    for key, prefix, label in _LEVEL_BOOKS:
        book = dict(label=label, available=False, note="journal unavailable", trades=0, wins=0, losses=0,
                    net_rs=None, fees_rs=None, signals=None, skipped=None, open=False, ended=False,
                    reasons={}, rows=[])
        out[key] = book
        try:
            last, sold, damaged = None, {}, 0
            with (Path(data)/"evidence"/(prefix+str(day)+".jsonl")).open(encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                    except ValueError:
                        damaged += 1
                        continue
                    if not isinstance(row, dict):
                        damaged += 1
                        continue
                    account = row.get("account")
                    if isinstance(account, dict) and account.get("day") == day:
                        last = account
                    events = row.get("events")
                    for e in events if isinstance(events, list) else ():
                        t = e.get("trade") if isinstance(e, dict) and e.get("kind") == "sold" else None
                        if isinstance(t, dict) and _number(t.get("net")) and _number(t.get("t_out")):
                            sold[t["t_out"]] = t          # a line written twice counts once
            trades = [sold[k] for k in sorted(sold)]
            reasons = {}
            for t in trades:
                why = str(t.get("reason") or "unknown")[:60]
                reasons[why] = reasons.get(why, 0) + 1
            notes = []
            if damaged:
                notes.append(f"{damaged} damaged line{'s' if damaged != 1 else ''} skipped")
            if last is None:
                notes.append("no account record for the day")
            else:
                if last.get("disabled"):
                    notes.append("book stopped itself · figures are what the journal holds")
                if last.get("warning"):
                    notes.append(str(last["warning"])[:240])
                booked = last.get("cash"), last.get("start")
                total = round(sum(t["net"] for t in trades), 2)
                if all(_number(v) for v in booked) and abs(booked[0]-booked[1]-total) > .011:
                    notes.append("closed rows do not add up to the account's balance")
            book.update(available=last is not None, note=" · ".join(notes), trades=len(trades),
                        wins=sum(1 for t in trades if t["net"] > 0), losses=sum(1 for t in trades if t["net"] < 0),
                        net_rs=round(sum(t["net"] for t in trades), 2),
                        fees_rs=round(sum(t["fees"] for t in trades if _number(t.get("fees"))), 2),
                        signals=last.get("signals") if last else None, skipped=last.get("skipped") if last else None,
                        open=bool(last and last.get("pos")), ended=bool(last and last.get("ended") is True),
                        reasons=reasons, rows=trades)
        except FileNotFoundError:
            pass
        except Exception:      # a report line must never stop the nightly reader
            book.update(available=False, note="journal could not be read")
    return out


def level_lines(books):
    for key, _, label in _LEVEL_BOOKS:
        b = books.get(key) or {}
        if not b.get("available"):
            yield label, "Unavailable", b.get("note") or "journal unavailable"
            continue
        reasons = ", ".join(f"{n} {why}" for why, n in sorted(b["reasons"].items(), key=lambda kv: (-kv[1], kv[0])))
        note = (f"{b['trades']} closed · {b['wins']} won · {b['losses']} lost · {b['signals']} signals · "
                f"{b['skipped']} skipped. Charges ₹{b['fees_rs']:,.2f}."
                + (f" Exits: {reasons}." if reasons else "")
                + (" Position still open." if b["open"] else "")
                + ("" if b["ended"] else " No clean end.")
                + (" " + b["note"] if b["note"] else ""))
        yield label, f"₹{b['net_rs']:+,.2f} booked after charges", note


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("day")
    p.add_argument("--data",default="data")
    p.add_argument("--json",action="store_true")
    args = p.parse_args()
    report = compare(args.data,args.day)
    extra = level_books(args.data, args.day)
    if args.json:
        try:
            print(json.dumps({**report, "level_books": extra}, allow_nan=False))
        except (TypeError, ValueError):
            print(json.dumps(report, allow_nan=False))
    else:
        print(args.day,"· S/R independent all-in paper books · estimated fills")
        for name,value,note in lines(report):
            print(name,"·",value,"·",note)
        for rank,b in report["books"].items():
            if b["observer"]:
                o = b["observer"]
                print(rank,_clock(o["firstAt"]),_clock(o["lastAt"]),"IST ·",o["publications"],"publications")
            for t in b["trades"]:
                if t.get("t_in") and t.get("t_out"):
                    print(rank,_clock(t["t_in"]),_clock(t["t_out"]),t["key"],t["qty"],t["entry"],t["exit"],
                          "· fees",t["fees"],"· net",t["net"],"·",t["reason"])
        try:
            print(args.day, "· S/R level books · independent all-in paper books · one day proves nothing")
            for name, value, note in level_lines(extra):
                print(name, "·", value, "·", note)
            for key, b in extra.items():
                for t in b["rows"]:
                    print(key, _clock(t.get("t_in")), _clock(t.get("t_out")), t.get("key"), t.get("side"), t.get("level"),
                          "strength", t.get("strength"), "score", t.get("score"), "·", t.get("qty"), t.get("entry"),
                          t.get("exit"), "· net", t.get("net"), "·", t.get("reason"))
        except Exception:      # the pair's report above is the contract; this part is extra
            print("S/R level books · summary unavailable")
    return 0 if report["booked_delta_rs"] is not None else 1


if __name__ == "__main__":
    import sys
    # Keep rupee amounts readable in Windows pipes as well as on the console.
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
