"""Verify prospective decisions, same-trade alternatives and executable outcomes after close.

No market data requests or tape reads. Each observed trade belongs to one source
book. Different time horizons and simultaneous hypothetical alternatives cannot
be added to one another or to the live account.
"""
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median

from .evolution_evidence import IST, _metric, _number, _rows
from .evolution_sr import _booked, _checked as check, _fees, _paise

PREFIX = {"srPaper": "sr-paper-", "srPaperWeighted": "sr-paper-weighted-", "srLevel": "sr-level-",
          "srAgree": "sr-agree-", "srTrap": "sr-trap-", "labExpansion": "premium-expansion-",
          "labContinuation": "premium-continuation-", "labProtection": "premium-protection-"}
NAMES = {"exit_pair": "Adaptive exit", "execution_pair": "Delayed ask", "limit_pair": "Spread recovery"}
LABELS = {"srPaper": "Raw", "srPaperWeighted": "Weighted", "srLevel": "Level", "srAgree": "Agreement",
          "srTrap": "Failed break", "labExpansion": "Premium", "labContinuation": "Trend", "labProtection": "Protection"}
IDENTITY = ("key", "t_in", "qty", "entry", "buyFee", "lot", "slice", "buyQuote", "buyDepth")


def _pos(x):
    return _number(x) and x > 0


def _units(x):
    return type(x) is int and x > 0


def _fresh(t, decision, quote, depth):
    check(all(_pos(x) for x in (t, decision, quote, depth)) and
          all(decision + .00005 < u <= t and t-u <= 3 for u in (quote, depth)))


def _purchase(qty, price, fee, lot, size, cash):
    check(all(_units(x) for x in (qty, lot, size)) and not qty % lot and _pos(price) and _pos(cash))
    check(_paise(fee) == _booked(_fees(qty, price, True, size)) and qty*price+fee <= cash+.00001)


def _net(qty, px, fee, price, size):
    check(_pos(price))
    return _booked(qty*(price-px)-fee-_fees(qty, price, False, size))


def _reprice(model, b, size):
    # Independent reconstruction from the frozen inputs rather than trusting the displayed sign.
    x = model["inputs"]
    blocks = x["blocks"]
    check(4 <= len(blocks) == model["blocks"] <= 10 and
          all(len(z) == 3 and all(_number(k) for k in z) for z in blocks))
    check(all(_number(x[k]) for k in ("delta", "gamma", "theta", "vega", "iv", "fut", "f30", "f60")))
    check(0 < x["delta"]*(1 if b["key"].endswith("|CE") else -1) <= 1 and x["gamma"] >= 0 and
          x["theta"] <= 0 and x["iv"] > 0 and x["vega"] > 0 and _pos(model["bid"]) and model["bid"] <= b["price"])
    cap = median(abs(a) for a, _, _ in blocks)
    drift = max(-cap, min(cap, x["fut"]-x["f30"]+(x["fut"]-x["f60"])/2))
    center = median(a for a, _, _ in blocks)

    def value(move, vol):
        delta, gamma = x["delta"], x["gamma"]
        # Integrate the initial slope up to the bound, then continue linearly.
        limit = (1 if delta > 0 else 0) if move > 0 else (0 if delta > 0 else -1)
        dx = move
        if gamma and (delta+gamma*move-limit)*move > 0:
            dx = (limit-delta)/gamma
        return (delta*dx+.5*gamma*dx*dx+(delta+gamma*dx)*(move-dx)
                + x["theta"]*(375/1440)+x["vega"]*vol)

    def money(change):
        qty = b["qty"]
        price = max(0, model["bid"]+change)
        return _booked((price-b["price"])*qty-b["fee"]-_fees(qty, price, False, size))/100

    scenarios = []
    for move, iv, change in blocks:
        iv = max(-x["iv"], iv)
        scenarios.append(money(value(move-center+drift, iv)+.5*(change-value(move, iv))))
    expected = _booked(median(scenarios))
    stable = money(value(drift, 0))
    check(_paise(model["expected"]) == expected and model["stable"] == stable
          and model["low"] == min(scenarios) and model["high"] == max(scenarios)
          and model["flat"] == money(0) and model["positive"] is (expected > 0 and stable > 0))


def _source(path, day, book):
    result = {}
    for row in _rows(path.parent / (PREFIX[book]+day+".jsonl"), limit=64, maximum=90000, require_newline=True):
        a = row["account"]
        check(a["day"] == day)
        for ev in row["events"]:
            field = {"bought": "position", "sold": "trade"}.get(ev["kind"])
            if field:
                item = ev[field]
                k = (ev["kind"], item["t_in"], item["key"])
                check(k not in result)
                result[k] = (item, a["cash"])
    return result


def _pair(row, saved, receipts, stats):
    kind, t, key = row["kind"], row["t_in"], row["key"]
    group = stats[kind][row["book"]]
    check(row["state"] in ("unknown", "matched", "missed"))
    known = row["baseNet"] is not None
    if known:
        trade, _ = saved["sold", t, key]
        check(all(row[k] == trade[k] for k in (*IDENTITY, "t_out", "exit", "fees",
                                                "sellTrigger", "sellQuote", "sellDepth")))
        check(row["at"] == row["t_out"] and row["sellTrigger"] >= t)
        _fresh(row["t_out"], row["sellTrigger"], row["sellQuote"], row["sellDepth"])
        check(_paise(row["baseNet"]) == _paise(trade["net"]) ==
              _net(row["qty"], row["entry"], row["buyFee"], row["exit"], row["slice"]))
        check(_paise(row["fees"]) == _booked(row["buyFee"]+_fees(row["qty"], row["exit"], False, row["slice"])))
    state = row["state"]
    group[state] += 1
    if state != "matched":
        check(row["altNet"] is None and row["delta"] is None)
        if state == "missed":
            check(known and kind != "exit_pair")
            group["missed_winners" if row["baseNet"] > 0 else "missed_other"] += 1
            group["missed_base_paise"] += _paise(row["baseNet"])
        return
    check(known)
    qty, px, fee = row["altQty"], row["altEntry"], row["altBuyFee"]
    _purchase(qty, px, fee, row["lot"], row["slice"], row["cash"])
    _fresh(row["altIn"], row["altDecision"], row["altBuyQuote"], row["altBuyDepth"])
    _fresh(row["altOut"], row["altTrigger"], row["altSellQuote"], row["altSellDepth"])
    check(row["altIn"] <= row["altTrigger"] < row["altOut"] <= row["t_out"])
    if kind == "exit_pair":
        check((qty, px, fee, row["altIn"], row["altDecision"], row["altBuyQuote"], row["altBuyDepth"]) ==
              (row["qty"], row["entry"], row["buyFee"], t, row["decision"], row["buyQuote"], row["buyDepth"]))
        if "exit_signal" in receipts:
            check(receipts["exit_signal"]["at"] == row["altTrigger"] and
                  receipts["exit_fill"]["at"] == row["altOut"] and receipts["exit_fill"]["altExit"] == row["altExit"])
            group["triggered"] += 1
        else:
            check(row["altOut"] == row["t_out"] and row["altExit"] == row["exit"] and
                  row["altTrigger"] == row["sellTrigger"])
    else:
        fill = receipts[kind.replace("_pair", "_fill")]
        check(fill["at"] == row["altIn"] and fill["altQty"] == qty and fill["altEntry"] == px)
        check(all(fill[k] == row[k] for k in ("altIn", "altBuyQuote", "altBuyDepth", "altBuyFee", "altDecision")))
        check(row["altDecision"] == t+1 and t+1 < row["altIn"] <= t+6 and
              row["altTrigger"] == row["sellTrigger"] and row["altOut"] == row["t_out"])
        if kind == "limit_pair":
            original = receipts["pair_open"]
            check(row["cap"] == original["cap"] == fill["cap"] ==
                  (original["entry"]+original["topBid"])/2 and row["worst"] == fill["worst"] and
                  px <= row["worst"]+.00000001 and row["worst"] <= row["cap"] and px < row["entry"]
                  and px+fee/qty < row["entry"]+row["buyFee"]/row["qty"])
    alt = _net(qty, px, fee, row["altExit"], row["slice"])
    check(alt == _paise(row["altNet"]) and
          _paise(row["altFees"]) == _booked(fee+_fees(qty, row["altExit"], False, row["slice"])))
    base = _paise(row["baseNet"])
    delta = alt-base
    check(_paise(row["delta"]) == delta)
    group["better" if delta > 0 else "worse" if delta < 0 else "same"] += 1
    group["lost_winners"] += int(base > 0 >= alt)
    group["losses_avoided"] += int(base < 0 <= alt)
    group["delta_paise"] += delta
    group["control_paise"] += base
    group["alternative_paise"] += alt

def review(path, day):
    signals, sources, controls = {}, {}, {}
    results = {k: defaultdict(Counter) for k in NAMES}
    groups = {k: Counter() for k in ("rotation", "covering", "breakout")}
    checks = Counter()
    missing_reasons = Counter()
    boundary = 0
    matched_events = {k: set() for k in NAMES}
    openings, finished, last, reset = [], False, 0, 0
    scored = []
    for expected, r in enumerate(_rows(path, limit=64, maximum=90000, require_newline=True), 1):
        t, k = r["at"], r["kind"]
        check(not finished and r["seq"] == expected and r["v"] == 1 and r["day"] == day and
              _pos(t) and t >= last and datetime.fromtimestamp(t, IST).date().isoformat() == day)
        last = t
        if k == "start":
            check(_pos(r["cash"]) and type(r["partial"]) is bool and
                  r.get("settings",{}).get("start",r["cash"]) == r["cash"])
            boundary += 1
            openings.append(r)
            continue
        check(bool(openings))
        if k == "finish":
            check(r["summary"]["ended"] is True and r["summary"]["at"] == t and
                  r["summary"]["day"] == day and r["summary"]["active"] == 0)
            finished = True
            break_at = r
        elif k in ("reset", "capacity", "conflict"):
            if k != "conflict":
                reset += 1
            if k == "reset":
                boundary += 1
                for reason in r.get("checks", ()):
                    checks["reset_"+reason] += 1
            checks[k] += 1
        elif k == "signal":
            ident, src = r["id"], r["source"]
            key = r["key"].split("|")
            check(ident not in signals and r["pattern"] == src["kind"] and src["kind"] in groups and
                  r["signal"] == t and key[:2] == ["NIFTY", "OPT"] and len(key) == 5 and key[2] >= day and
                  _units(src["strike"]) and src["strike"] % 50 == 0 and str(src["strike"]) == key[3] and
                  key[4] == src["rr"] and src["rr"] in ("CE", "PE") and r["cash"] == openings[-1]["cash"])
            if src["kind"] == "covering":
                check(src["stressAt"] <= src["oiFrom"] < src["oiTo"] < t and
                      _pos(src["oiDrop"]) and src["oiDrop"] <= src["priorOI"] and _pos(src["bidLift"]))
            if src["kind"] == "rotation":
                check(src["turnAt"] < t and src["rangeLow"] < r["fut"] < src["rangeHigh"]
                      and 25 <= src["regained"] <= 75)
            groups[r["pattern"]]["signals"] += 1
            signals[ident] = {"signal": r, "boundary": boundary, "protocol": openings[-1].get("protocol", 1)}
        elif k in ("entry", "miss", "outcome"):
            p = signals[r["id"]]
            c = p["signal"]
            g = groups[c["pattern"]]
            check("miss" not in p)
            if p["boundary"] != boundary:
                # The only legal crossover is explicit disposal of interrupted work.
                check(r.get("why") == "Worker restart" and k in ("miss", "outcome") and
                      r.get("net") is None and r["at"] == openings[-1]["at"])
            if k == "miss":
                check("entry" not in p and r["why"])
                p[k] = r
                g["missed"] += 1
            elif k == "entry":
                check("entry" not in p and r["key"] == c["key"] and t <= c["signal"]+5)
                if p["protocol"] >= 2:
                    check(type(r["instrument"]) is int and r["instrument"] >= 0 and
                          c.get("instrument") in (None, r["instrument"]))
                _fresh(t, c["signal"], r["quoteAt"], r["depthAt"])
                _purchase(r["qty"], r["price"], r["fee"], c["lot"], c["slice"], c["cash"])
                p[k] = r
                g["priced"] += 1
                m = r["model"]
                if not m["why"]:
                    _reprice(m, r, c["slice"])
                    g["forecasts"] += 1
            else:
                b, h = p["entry"], r["h"]
                check(h in (60, 180) and h not in p)
                p[h] = r
                if r["net"] is None:
                    check(bool(r["why"]))
                    g[f"missing_{h}"] += 1
                    missing_reasons[r["why"]] += 1
                    continue
                if p["protocol"] >= 2:
                    check(((r["identity"] == "instrument" and type(r["instrument"]) is int and
                            r["instrument"] == b["instrument"]) or
                           (r["identity"] == "expiryDepth" and r["instrument"] is None)) and
                          r["due"] == b["at"]+h and
                          r["clock"]["published"] == t and type(r["gap"]) is bool and
                          isinstance(r["failed"], list) and r["gap"] == bool(r["failed"]))
                    if r["gap"]:
                        g[f"gap_{h}"] += 1
                check(b["at"]+h < t <= b["at"]+h+3 and r["key"] == c["key"] and r["qty"] == b["qty"])
                _fresh(t, b["at"]+h, r["quoteAt"], r["depthAt"])
                net = _net(r["qty"], b["price"], b["fee"], r["price"], c["slice"])
                check(net == _paise(r["net"]) and type(r["overlap"]) is bool)
                g[f"marks_{h}"] += 1
                g[f"positive_{h}"] += int(net > 0)
                if r["overlap"]:
                    g[f"overlap_{h}"] += 1
                elif h == 60 and not b["model"]["why"]:
                    q = b["model"]
                    scored.append((q["expected"], q["flat"], q["positive"], r["net"]))
        else:
            book = r["book"]
            check(book in PREFIX)
            if book not in sources:
                sources[book] = _source(path, day, book)
            saved = sources[book]
            ident = (book, r["t_in"], r["key"])
            if openings[-1].get("protocol", 1) >= 2:
                check(type(r["instrument"]) is int and r["instrument"] >= 0)
            if k == "pair_open":
                check(ident not in controls and t == r["t_in"])
                bought, cash = saved["bought", t, r["key"]]
                check(cash == r["cash"] and all(bought[d] == r[d] for d in IDENTITY))
                check(r["decision"] == bought.get("confirmation", bought["trigger"]))
                _purchase(r["qty"], r["entry"], r["buyFee"], r["lot"], r["slice"], cash)
                _fresh(t, r["decision"], r["buyQuote"], r["buyDepth"])
                controls[ident] = {k: r, "boundary": boundary}
            else:
                receipts = controls[ident]
                check(receipts["pair_open"].get("instrument") == r.get("instrument"))
                check(receipts["boundary"] == boundary and k not in receipts and all(receipts["pair_open"][d] == r[d]
                                               for d in (*IDENTITY, "decision", "cash")))
                if k in NAMES:
                    _pair(r, saved, receipts, results)
                    if r["state"] == "matched":
                        matched_events[k].add((r["t_in"], r["key"]))
                else:
                    check(k in ("exit_signal", "exit_fill", "execution_fill", "execution_miss", "limit_fill", "limit_miss"))
                receipts[k] = r
    check(finished)
    summary = break_at["summary"]
    # An append-only restart leaves pre-interruption observations incomplete.
    # A missing terminal issue is never converted to a zero or a simulated exit.
    partial = len(openings) != 1 or bool(openings[0]["partial"]) or bool(summary.get("partial"))
    # Old journals may have lost pending work at a restart. Count it explicitly.
    # Never synthesize an alternate fill or reward the partially observed path.
    for (book, _, _), row in controls.items():
        for k in NAMES.keys() - row.keys():
            check(partial and row["boundary"] < boundary)
            results[k][book]["unknown"] += 1
            checks["unresolved_controls"] += 1
    complete_counts = not partial or (all(o.get("protocol") == 2 and not o.get("priorMissing")
                                          for o in openings) and summary.get("restarts") == len(openings)-1)
    if not complete_counts:
        for row in signals.values():
            if "miss" in row:
                continue
            g = groups[row["signal"]["pattern"]]
            if "entry" not in row:
                g["missed"] += 1
                checks["unresolved_signals"] += 1
            else:
                for h in (60, 180):
                    if h not in row:
                        g[f"missing_{h}"] += 1
                        missing_reasons["Unresolved before restart"] += 1
    totals = sum(groups.values(), Counter())
    if complete_counts:
        check(all("miss" in row or {"entry", 60, 180} <= row.keys() for row in signals.values()))
        if openings[-1].get("protocol") == 2:
            check(summary["marked180"] == totals["marks_180"] and
                  summary["positive180"] == totals["positive_180"] and
                  summary["gapMarks"] == totals["gap_60"]+totals["gap_180"])
        for field, value in (("opportunities", len(signals)), ("quoted", totals["priced"]),
                             ("missed", totals["missed"]), ("marked", totals["marks_60"]),
                             ("missing", totals["missing_60"]+totals["missing_180"]),
                             ("positive", totals["positive_60"]), ("projected", totals["forecasts"])):
            check(summary[field] == value)
        for name, k in zip(("exitPairs", "entryPairs", "limitPairs"), NAMES):
            check(summary[name] == sum(v["matched"] for v in results[k].values()))
    coverage = break_at["coverage"]
    check(all(type(coverage[k]) is int and coverage[k] >= 0 for k in
              ("gaps", "ageRejected", "reordered", "inputRejected", "seqResets")))
    quality = not (partial or reset or any(coverage.values()) or summary["interruptions"])
    # Require a full session, on the configured clock, before cross-day use.
    # Never infer coverage just from the existence of a terminal row.
    start = openings[0]
    opening = datetime.fromisoformat(day+"T09:15:00+05:30").timestamp()
    close = datetime.fromisoformat(day+"T"+start.get("close","15:45")+":00+05:30").timestamp()
    whole = bool(quality and start["build"] and opening-2 <= start["at"] <= opening+5
                 and last >= close-5 and not totals["missing_60"] and not totals["missing_180"])
    errors = dict(n=len(scored), model_abs_rs=round(sum(abs(p-y) for p, _, _, y in scored), 2),
                  flat_abs_rs=round(sum(abs(p-y) for _, p, _, y in scored), 2),
                  paid=sum(1 for _, _, good, y in scored if good and y > 0),
                  false_positives=sum(1 for _, _, good, y in scored if good and y <= 0),
                  missed_positive=sum(1 for _, _, good, y in scored if not good and y > 0))
    # A clock check for the next prospective entry study. Both independently
    # repriced bids must come from one purchase. A stale futures print is
    # independent of the option's own bid/size clocks and stays disclosed.
    dual = sum(p["protocol"] >= 2 and all(h in p and _number(p[h].get("net")) for h in (60, 180))
               for p in signals.values())
    return dict(patterns=groups, pairs={k: dict(v) for k, v in results.items()}, clocks=coverage,
                paired_horizons=dual,
                due=2*totals["priced"], measured=totals["marks_60"]+totals["marks_180"],
                pause_marks=totals["gap_60"]+totals["gap_180"], missing_reasons=dict(missing_reasons),
                distinct_matched={k: len(v) for k, v in matched_events.items()},
                distinct_purchases=len(set().union(*matched_events.values())),
                signals=len(signals), controls=len(controls), continuous=quality,
                starts=len(openings), checks=checks, forecast=errors, build=start["build"],
                settings=start.get("settings"), full_session=whole)


def analyze(path, day, out):
    report = review(path, day)
    out["detail"]["opportunity_study"] = report
    label = "Recorded" if report["continuous"] else "Partial"
    if not report["continuous"]:
        out["issues"].append("Opportunity study interrupted. Comparisons are descriptive only.")
    _metric(out, f"{label} · Observation coverage", f'{report["measured"]}/{report["due"]} full bids',
            f'{report["starts"]} worker starts. {report["pause_marks"]} bids across a futures pause. '
            'Only endpoint prices verified. Missing outcomes are unknown. '+
            ', '.join(f'{reason} ({n})' for reason, n in report["missing_reasons"].items()))
    for kind, title in (("rotation", "Range turns"), ("covering", "Possible covering"), ("breakout", "Breaks")):
        g = report["patterns"][kind]
        _metric(out, f"{label} · {title}", f'{g["priced"]}/{g["signals"]} later asks',
                f'Positive full bids after fees at 60s {g["positive_60"]}/{g["marks_60"]}, '
                f'at 180s {g["positive_180"]}/{g["marks_180"]}. '
                f'{g["missing_60"]+g["missing_180"]} missing, {g["overlap_60"]} first-minute pair overlaps. '
                'Observations can overlap. Seller identity unknown.')
    m = report["forecast"]
    n = m["n"]
    _metric(out, f"{label} · 60s premium forecast",
            f'₹{m["model_abs_rs"]/n:,.2f} vs ₹{m["flat_abs_rs"]/n:,.2f}' if n else "Awaiting later bids",
            f'Mean absolute error vs unchanged bid on {n} observations while the pair stayed flat. '
            f'{m["paid"]} correct positives, {m["false_positives"]} false positives, '
            f'{m["missed_positive"]} positive outcomes missed. Lower error is better.')
    for k, title in NAMES.items():
        details = report["pairs"][k]
        a = sum(details.values(), Counter())
        differences = " · ".join(
            f'{LABELS[book]} ₹{g["delta_paise"]/100:+,.2f} ({g["matched"]} matched)'
            + (f', missed controls ₹{g["missed_base_paise"]/100:+,.2f}' if g["missed"] else "")
            for book, g in details.items() if g["matched"] or g["missed"])
        _metric(out, f"{label} · {title}", f'{a["better"]} better · {a["worse"]} worse · {a["same"]} equal',
                f'{a["missed"]} missed including {a["missed_winners"]} winners, {a["unknown"]} unknown. '
                f'{a["lost_winners"]} winners lost, {a["losses_avoided"]} losses avoided. '
                f'{report["distinct_matched"][k]} distinct matched purchase times and contracts. '
                'Matched differences after charges. Books overlap. '+differences)


def history(days):
    """Compare only complete records under the same observer, rules and account setup."""
    day = days[-1]
    current = day.get("opportunity234") or {}
    if not current:
        return []
    items = []
    for d in days[-20:]:
        q = d.get("opportunity234") or {}
        if (q.get("full_session") and d.get("issues")==[] and d.get("mark") and not d.get("late")
                and d["mark"] == day.get("mark") and d.get("review_version") == day.get("review_version")
                and q.get("build") == current.get("build") and q.get("settings")
                and q["settings"] == current.get("settings")):
            items.append(q)
    n = sum(q["forecast"]["n"] for q in items)
    delta = sum(q["forecast"]["model_abs_rs"]-q["forecast"]["flat_abs_rs"] for q in items)
    return [dict(label="Full sessions · 60s forecast vs unchanged bid",
                 value=f"₹{delta/n:+,.2f} error difference" if n else "Collecting comparable dates",
                 note=f"{len(items)}/{min(20,len(days))} sessions matched. {n} marks while the pair stayed flat. "
                      "Negative means smaller absolute error. Overlapping observations can share a market move.")]
