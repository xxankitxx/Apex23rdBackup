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
    _checked(rank in ("raw", "weighted", "expansion", "continuation", "protection"), "unknown paper book")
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
            strict = "ranking" in x or "observer" in row or rank != "raw"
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
                 terms[8:] == ([] if rank=="raw" else [rank]), "policy tag mismatch")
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


# The three level books of 29 Dec use a different signal protocol from the pair.
# A checkpoint carries an event delta, a rolling ten-trade ledger and older totals.
_LEVEL_BOOKS = (("level", "sr-level-", "Buy at the level"),
                ("agree", "sr-agree-", "Level and score agree"),
                ("trap", "sr-trap-", "Failed break"))
_LEVEL_LEG = ("key", "strike", "expiry", "rr", "level", "strength", "side", "score", "quality", "fut", "line")
_MARKS = ("net", "bid", "peak", "trough", "markAt")


def _level_reading(signal, row, day, terms):
    """Check the source reading, including touches rejected before arming a buy."""
    at = row["account"]["at"]
    sign = 1 if signal["side"] == "support" else -1
    history = row["srHistory"]
    point = history["rows"][0]
    expiry = history["expiry"]
    level, fut, score, quality = (signal[k] for k in ("level", "fut", "score", "quality"))
    _checked(history["day"] == day and history["mode"] == "live" and
             date.fromisoformat(expiry).isoformat() == expiry >= day and
             _time(day, terms[5])-2 <= at < _time(day, terms[6] if expiry == day else terms[8])+2 and
             signal["side"] in ("support", "resistance") and
             history["last"] == point["at"] == at and _number(fut) and point["fut"] == fut > 0 and
             _number(quality) and 0 < quality == point["quality"] <= 1 and _number(score) and
             abs(_paise(score)) <= 10000 and _number(point["value"]) and abs(score - point["value"]) <= .00500001 and
             _number(level) and level > 0 and type(signal["strength"]) is int and
             terms[9] <= signal["strength"] <= 100 and sign*(fut-level) >= 0 and
             (terms[0] == "trap" or sign*(fut-level) <= 3), "signal or reading mismatch")
    return sign


def _level_signal(signal, row, mode, day, terms):
    sign = _level_reading(signal, row, day, terms)
    level, at, right, expiry, strike = (signal[k] for k in ("level", "at", "rr", "expiry", "strike"))
    _checked(signal["action"] == "buy" and row["srHistory"]["expiry"] == expiry and
             right == ("CE" if sign > 0 else "PE") and type(strike) is int and strike > 0 and strike % 50 == 0 and
             signal["key"] == f"NIFTY|OPT|{expiry}|{strike}|{right}" and
             (mode != "agree" or (sign*signal["score"] >= 15 and signal["quality"] >= .4)) and
             ("episode" not in signal or (type(signal["episode"]) is int and signal["episode"] > 0)),
             "invalid signal contract or score")
    if mode == "trap":
        _checked(_number(signal["extreme"]) and signal["line"] == signal["extreme"] > 0 and
                 sign*(level-signal["extreme"]) >= 6 and _number(signal["breakAt"]) and
                 row["observer"]["firstAt"] <= signal["breakAt"] < at <= signal["breakAt"] + 300,
                 "invalid failed break")
        return _LEVEL_LEG + ("extreme", "breakAt")
    _checked(signal["line"] == level - sign*6, "invalid level touch")
    return _LEVEL_LEG


def _level_buy(position, signal, at, funds):
    qty, entry, lot, size = (position[k] for k in ("qty", "entry", "lot", "slice"))
    _checked(all(type(n) is int and 0 < n < 2**53 for n in (qty, lot, size)) and qty % lot == 0 and
             _number(entry) and entry > 0 and position["t_in"] == at and
             position["trigger"] == signal["at"] < at <= signal["at"]+5 and position["why"] == signal["reason"] and
             position.get("episode") == signal.get("episode") and
             _fresh(position, "buy", signal["at"], at) and all(position[k] is None for k in _MARKS),
             "unmatched purchase")
    fee = _fees(qty, entry, True, size)
    # The journal proves funding for this sweep, not what further depth was available.
    _checked(_paise(position["buyFee"]) == _booked(fee) and
             qty*entry + max(position["buyFee"], fee) <= funds + 1e-8, "invalid buy fee or funding")


def _level_sale(trade, request, at):
    _checked(trade["t_out"] == at and trade["sellTrigger"] == request["at"] < at and
             trade["reason"] == request["reason"] and _number(trade["exit"]) and trade["exit"] > 0 and
             _fresh(trade, "sell", request["at"], at), "unmatched sale")
    charge = trade["buyFee"] + _fees(trade["qty"], trade["exit"], False, trade["slice"])
    gross = trade["qty"] * (trade["exit"] - trade["entry"])
    _checked(_paise(trade["fees"]) == _booked(charge) and _paise(trade["net"]) == _booked(gross - charge),
             "sale fees or net mismatch")
    return gross


def _read_level(path, day, mode, label):
    observer = pending = bought = None
    leg = ()
    signals = skipped = net = fees = wins = losses = high = fall = revision = 0
    gross = 0.
    trades, reasons, warnings = [], {}, []
    prior = dict(net=0, fees=0, wins=0, losses=0)
    ended = False
    for row in _rows(path, limit=64, maximum=25000, require_newline=True):
        x, events = row["account"], row["events"]
        at = x["at"]
        if observer is None:
            build, policy = row["gatewayBuild"], x["policy"]
            terms = json.loads(policy)
            # Use the v1 policy saved by sr-level-books.js to grade that session.
            _checked(isinstance(build, str) and len(build) == 8 and all(c in "0123456789abcdef" for c in build)
                     and isinstance(terms, list) and len(terms) == 17 and terms[0] == mode and
                     all(_number(v) and v > 0 for v in terms[1:5]) and
                     all(len(v) == 5 and _time(day, v) for v in terms[5:9]) and
                     terms[5] < terms[6] < terms[7] <= terms[8] and
                     terms[9:] == [40 if mode == "trap" else 60, 3, 7.5, 6, 300, 15, .4, 10],
                     "level policy mismatch")
            start = _paise(terms[1])
            _checked(not events or events[0]["kind"] == "end", "missing opening checkpoint")
        _checked(not ended and x["day"] == day and _number(at) and
                 datetime.fromtimestamp(at, IST).date().isoformat() == day and
                 (not observer or at > observer["lastAt"]) and not x.get("disabled") and
                 type(x["v"]) is int and x["v"] == 1 and x["book"] == "sr"+mode.title() and x["name"] == label and
                 row["gatewayBuild"] == build and x["policy"] == policy and _paise(x["start"]) == start and
                 isinstance(events, list) and (events or observer is None) and
                 all(type(x[k]) is int for k in ("signals", "skipped", "closed", "wins", "losses", "revision")) and
                 x["revision"] == revision + len(events), "account or revision mismatch")
        old = observer
        observer = _coverage(row, day, old)
        _checked(observer["close"] in ("15:30", "15:45") and "lastRankAt" in observer and
                 observer["gapCount"] < observer["publications"] and observer["guardCount"] <= observer["publications"] and
                 "rankReadings" in observer and "rejected" in observer, "missing observer data")
        if old:
            added = observer["rankReadings"] - old["rankReadings"]
            publications = observer["publications"] - old["publications"]
            _checked(added <= publications and
                     (observer["lastRankAt"] > old["lastAt"] if added else observer["lastRankAt"] == old["lastRankAt"]),
                     "invalid observer readings")
            # Even when the gap counter is zero, two isolated snapshots cannot cover the day.
            if not observer["gapCount"] and at-old["lastAt"] > 4.5*publications and "Sparse observations" not in warnings:
                warnings.append("Sparse observations")
        revision = x["revision"]
        warning = x["warning"]
        _checked(isinstance(warning, str))
        for msg in warning.split(" | "):
            if msg and msg not in warnings:
                warnings.append(msg[:240])
        for i, e in enumerate(events):
            kind, when = e["kind"], e["at"]
            restart = kind == "skipped" and e["reason"] == "Unfilled signal cancelled at restart"
            # Only reset() writes a cancellation at the saved checkpoint's time.
            _checked(_number(when) and (not i or (i == 1 and kind == "end" and events[0]["kind"] == "skipped")) and
                     (old and observer["restarts"] > old["restarts"] and old["lastAt"] <= when < at
                      if restart else when == at), "event order mismatch")
            if kind == "signal":
                _checked(bought is None and pending is None and isinstance(e["reason"], str) and e["reason"])
                leg = _level_signal(e, row, mode, day, terms)
                signals += 1
                pending = {k: v for k, v in e.items() if k != "kind"}
            elif kind == "skipped":
                _checked(bought is None and isinstance(e["signal"], dict))
                if pending is None:
                    # A disagreement or missing contract is rejected before an order exists.
                    seen = e["signal"]
                    sign = _level_reading(seen, row, day, terms)
                    expected = ("Score does not agree with the level" if mode == "agree" and sign*seen["score"] < 15
                                else "Coverage below 40%" if mode == "agree" and seen["quality"] < .4
                                else "Missing ATM contract or S/R reading")
                    _checked(e["reason"] == expected)
                    signals += 1
                else:
                    _checked(e["signal"] == pending and e["reason"] in (
                        "Unfilled signal cancelled at restart", "Session ended", "Signal interrupted or expired",
                        "Level gave way before a fill", "No fresh full-size ask within five seconds",
                        "Fee-funded quantity unavailable"))
                skipped += 1
                pending = None
            elif kind == "bought":
                _checked(bought is None and pending is not None and pending["action"] == "buy" and
                         all(e["position"][k] == pending[k] for k in leg) and x["pos"] == e["position"] and
                         at < _time(day, terms[6] if pending["expiry"] == day else terms[8])+2 and
                         all(observer[k] == old[k] for k in ("restarts", "gapCount", "guardCount")),
                         "missing or interrupted buy signal")
                _level_buy(e["position"], pending, at, (start+net)/100)
                bought = {k: v for k, v in e["position"].items() if k not in _MARKS}
                pending = None
            elif kind == "sell trigger":
                _checked(bought and pending is None and e["action"] == "sell" and at > bought["t_in"] and
                         all(e[k] == bought[k] for k in leg) and e["reason"] in (
                             "Break low or high passed" if mode == "trap" else "Level broken",
                             "Net target", "Net stop", "Half of net peak returned", "Holding limit", "Session flatten"),
                         "unmatched exit request")
                pending = {k: v for k, v in e.items() if k != "kind"}
            elif kind == "sold":
                t = e["trade"]
                _checked(bought and pending and pending["action"] == "sell" and
                         at < _time(day, "15:30" if bought["expiry"] == day else observer["close"]) and
                         all(t[k] == v for k, v in bought.items()), "missing position or exit request")
                gross += _level_sale(t, pending, at)
                net += _paise(t["net"])
                fees += _paise(t["fees"])
                wins += int(t["net"] > 0)
                losses += int(t["net"] < 0)
                high = max(high, net)
                fall = max(fall, high - net)
                reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
                trades.append(t)
                if len(trades) > 10:
                    first = trades[-11]
                    prior["net"] = (_paise(prior["net"]) + _paise(first["net"]))/100
                    prior["fees"] = (_paise(prior["fees"]) + _paise(first["fees"]))/100
                    prior["wins"] += int(first["net"] > 0)
                    prior["losses"] += int(first["net"] < 0)
                bought = pending = None
            else:
                _checked(kind == "end" and i == len(events)-1 and (not pending or bought is not None))
                ended = True
        _checked(x.get("ended", False) is ended and x["pending"] == pending and
                 (x["pos"] is None if bought is None else all(x["pos"][k] == v for k, v in bought.items())) and
                 (x["signals"], x["skipped"], x["wins"], x["losses"], x["closed"]) ==
                 (signals, skipped, wins, losses, len(trades)) and
                 _paise(x["cash"]) == start + net >= 0 and _paise(x["fees"]) == fees and
                 x["trades"] == trades[-10:][::-1] and x["prior"] == prior, "account balance or ledger mismatch")
    _checked(observer is not None)
    if observer["firstAt"] > _time(day, "09:15")+5:
        warnings.append("Late start")
    if observer["rankReadings"] == 0:
        warnings.append("No readings eligible for the S/R rankings")
    for key, name in (("gapCount", "observation breaks"), ("publicationGaps", "missing publication slots"),
                      ("rejected", "rejected publications"), ("guardCount", "guard pauses"),
                      ("restarts", "observer restarts")):
        if observer[key]:
            warnings.append(f"{observer[key]} {name}")
    if not ended or at < _time(day, observer["close"])-2:
        warnings.append("No clean end")
    if bought:
        warnings.append("Position still open")
    elif pending:
        warnings.append("Buy still pending")
    settled = not warnings
    # Partial days retain only reconciled sales. No mark or pending order is a sale.
    booked = net/100 if settled or trades else None
    return dict(label=label, available=True, settled=settled, ended=ended, open=bought is not None,
                pending=pending["action"] if pending else None, warnings=warnings, note=" · ".join(warnings),
                start=start/100, build=build, policy=terms, observer=observer, signals=signals, skipped=skipped,
                fills=len(trades)+int(bool(bought)), trades=len(trades), losses=losses, wins=wins,
                flat=len(trades)-losses-wins, gross_rs=round(gross, 2) if booked is not None else None,
                fees_rs=fees/100 if booked is not None else None, drawdown_rs=fall/100 if booked is not None else None,
                net_rs=booked if settled else None, reported_net=booked if settled else None,
                observed_sold_rs=booked, reasons=reasons, rows=trades), x.get("market")


def _shared_market(copies):
    """Use one latest checkpoint. Older copies may belong to books that stopped early."""
    if not copies:
        return None
    at = max(o["lastAt"] for o, _ in copies)
    latest = [(o, m) for o, m in copies if o["lastAt"] == at]
    observer, market = latest[0]
    try:
        if not all(m == market for _, m in latest):
            return dict(available=False, note="Market counts disagree across journals.")
        since, episodes, gaps = market["since"], market["episodes"], market["gaps"]
        kinds = ("approach", "touch", "rejection", "break", "acceptance", "failedBreak", "reclaim",
                 "retest", "invalidation")
        counts = {k: market["counts"][k] for k in kinds}
        _checked(_number(since) and observer["firstAt"] <= since <= at and market["absorption"] == "unverified" and
                 all(type(n) is int and 0 <= n <= observer["publications"]*12 for n in (episodes, gaps)) and
                 all(type(n) is int and 0 <= n <= episodes for n in counts.values()) and
                 counts["failedBreak"] == counts["reclaim"] <= counts["break"] and
                 counts["retest"] <= counts["touch"] and counts["acceptance"] <= counts["break"] and
                 sum(counts.values()) >= episodes)
        return dict(available=True, since=since, through=at, episodes=episodes, counts=counts,
                    gaps=gaps, absorption="unverified")
    except (KeyError, TypeError, ValueError, ArithmeticError, RecursionError):
        return dict(available=False, note="No verified market counts for this session.")


def level_market_line(market):
    if not market["available"]:
        return "Unavailable", market["note"]
    c = market["counts"]
    return (f"{market['episodes']:,} observed visits · {market['gaps']:,} interruptions",
            f"{_clock(market['since'])}–{_clock(market['through'])} IST. "
            f"{c['approach']} approaches · {c['touch']} touches · {c['rejection']} rejections · "
            f"{c['break']} breaks · {c['acceptance']} accepted · {c['failedBreak']} failed · "
            f"{c['reclaim']} reclaims · {c['retest']} retests · {c['invalidation']} invalidations. "
            "Stages can overlap within a visit. Absorption is unverified.")


def level_report(data, day):
    """Reconcile each account independently of the optional shared price history."""
    out, copies = {}, []
    for mode, prefix, label in _LEVEL_BOOKS:
        missing = dict(label=label, available=False, note="journal unavailable", settled=False, ended=False,
                       open=None, pending=None, trades=None, wins=None, losses=None, signals=None, skipped=None,
                       net_rs=None, reported_net=None, observed_sold_rs=None, fees_rs=None, reasons={}, rows=[])
        out[mode] = missing
        try:
            if date.fromisoformat(day).isoformat() != day:
                continue
            path = Path(data)/"evidence"/(prefix+day+".jsonl")
            result, market = _read_level(path, day, mode, label)
            json.dumps(result, allow_nan=False)
            out[mode] = result
            if market is not None:
                copies.append((result["observer"], market))
        except FileNotFoundError:
            pass
        except (KeyError, IndexError, TypeError, AttributeError, ArithmeticError, OSError, ValueError, RecursionError):
            missing["note"] = "journal failed reconciliation"
    return out, _shared_market(copies)


def level_books(data, day):
    """Return only the independent ledgers, without duplicating shared price counts."""
    return level_report(data, day)[0]


def level_lines(books):
    for key, _, label in _LEVEL_BOOKS:
        b = books.get(key) or {}
        if not b.get("available"):
            yield label, "Unavailable", b.get("note") or "journal unavailable"
            continue
        reasons = ", ".join(f"{n} {why}" for why, n in sorted(b["reasons"].items(), key=lambda kv: (-kv[1], kv[0])))
        note = (f"{b['losses']} lost · {b['wins']} won · {b['flat']} flat · {b['trades']} closed. "
                f"{b['signals']} signals · {b['skipped']} skipped · {b['fills']} filled.")
        value = "Result withheld"
        if b["observed_sold_rs"] is not None:
            value = f"₹{b['observed_sold_rs']:+,.2f} booked after charges"
            if not b["settled"]:
                value += " · provisional"
            note += (f" Gross ₹{b['gross_rs']:+,.2f}. Closed fees ₹{b['fees_rs']:,.2f}. "
                     f"Maximum booked drawdown ₹{b['drawdown_rs']:,.2f}.")
        if reasons:
            note += f" Exits · {reasons}."
        if b["note"]:
            note += " " + b["note"] + "."
        yield label, value, note


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("day")
    p.add_argument("--data",default="data")
    p.add_argument("--json",action="store_true")
    args = p.parse_args()
    report = compare(args.data,args.day)
    extra, market = level_report(args.data, args.day)
    if args.json:
        try:
            print(json.dumps({**report, "level_books": extra, "level_market": market}, allow_nan=False))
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
            if market:
                print("Shared S/R activity", *level_market_line(market), sep=" · ")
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
