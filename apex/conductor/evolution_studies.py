"""After-close checks of forward observations. No market or strategy calls.

An entry experiment compares independent, fully funded probes. An exit
experiment changes one exit of a real purchase. Neither is a second NAV.
"""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from math import isclose
from pathlib import Path
from statistics import fmean

from .evolution_evidence import IST, _number, _rows
from .evolution_sr import _checked as check, _fees, _booked, _paise, _time
from .opportunity234 import _fresh, _pos, _units

POLICY = "observations-253-v1"
FIRST = "2027-01-04"


def _near(x, y):
    return _number(x) and _number(y) and isclose(x, y, rel_tol=0, abs_tol=1e-7)


def _support(r, before=False):
    rows = r["componentsBefore" if before else "components"]
    t = r["breach" if before else "signal"]
    check(300 <= t-r["referenceBefore" if before else "reference"] <= 305)
    check(len(rows) == len({v[0] for v in rows}) == len({v[1] for v in rows}) == 14)
    check(all(_pos(w) and _pos(old) and _pos(px) for _, _, w, old, px in rows))
    total = sum(v[2] for v in rows)
    weight = sum(w for _, _, w, old, px in rows if (px-old)*(1 if r["rr"] == "CE" else -1) > 0)
    check(_near(total, r["weight"]) and _near(weight*100/total, r["supportBefore" if before else "supportNow"]))
    return [v[:3] for v in rows]


def _inspect_signal(r, controls, used, last):
    leg, t = r["rr"], r["at"]
    check(leg in ("CE", "PE") and r["expiry"] >= r["day"] and _pos(r["spot"]))
    check(_units(r["strike"]) and r["strike"] % 50 == 0 and -25 < r["spot"] - r["strike"] <= 25)
    check(r["key"] == f'NIFTY|OPT|{r["expiry"]}|{r["strike"]}|{leg}' and
          type(r["instrument"]) is int and r["instrument"] >= 0)
    check(_units(r["lot"]) and _units(r["slice"]) and r["signal"] == t and 0 <= t-r["print"] <= 3)
    check(_pos(r["bid"]) and r["ask"] >= r["bid"] and
          _near(r["spread"], 200*(r["ask"]-r["bid"])/(r["ask"]+r["bid"])))
    a = r["setup"]
    check(a["state"] == "confirmed" and a["qualified"] is True and a["seq"] == 1 and
          a["follow"] is True and a["held"] is True and a["prior15"] and a["bounce"]
          and a[leg.lower()] == r["strike"])
    current = _support(r)
    if r["kind"] == "fbControl":
        controls.append(r)
        return
    check(current == _support(r, True) and r["supportNow"] >= 60-1e-9 and
          r["supportNow"] - r["supportBefore"] >= 10-1e-9)
    side = 1 if leg == "CE" else -1
    minutes = r["minutes"]
    first = int(r["breachPrint"]//60)*60 - 300
    check(len(minutes) == 5 and all(
        m["start"] == first+i*60 and m["start"] <= m["first"] <= m["last"] < m["start"]+60
        and _units(m["n"]) and 0 < m["lo"] <= m["hi"] for i, m in enumerate(minutes)))
    check(r["level"] == (min(m["lo"] for m in minutes) if side == 1 else max(m["hi"] for m in minutes)))
    check(r["side"] == side and 0 < t-r["breach"] <= 30 and 0 <= r["breach"]-r["breachPrint"] <= 3
          and 0 < r["print"]-r["breachPrint"] <= 30 and (r["level"]-r["breachFut"])*side >= 5
          and (r["fut"]-r["level"])*side >= 5)
    key = leg, r["level"]
    check(t - last.get(key, 0) >= 60)
    last[key] = t
    # Only past decisions enter this ranking. Their fills and profits are never consulted.
    candidates = []
    for c in controls:
        if (c["id"] not in used and c["rr"] == leg and c["expiry"] == r["expiry"] and
                240 <= t-c["signal"] <= 900 and abs(c["spread"]-r["spread"]) <= .20+1e-10):
            rank = sha256((r["id"]+"|"+str(c["signal"])).encode()).hexdigest()
            candidates.append((rank, c["id"]))
    check((r.get("rank"), r["control"]) == min(candidates, default=(None, None)))
    if candidates:
        used.add(r["control"])


def _buy(s, r):
    q, price, lot, size = r["qty"], r["price"], s["lot"], s["slice"]
    check(r["fill"] == r["at"] and r["at"] <= s["signal"]+5 and _units(q) and q % lot == 0)
    check(r["instrument"] == s["instrument"] and r["key"] == s["key"])
    _fresh(r["at"], s["signal"], r["quoteAt"], r["depthAt"])
    asks = r["asks"]
    check(1 <= len(asks) <= 5 and all(_pos(p) and _units(n) for p, n in asks) and
          all(a[0] < b[0] for a, b in zip(asks, asks[1:])))
    check(_paise(r["fee"]) == _booked(_fees(q, price, True, size)))
    check(_paise(r["debit"]) == _booked(q*price+r["fee"]) <= _paise(s["cash"]))

    def cost(n):
        remaining, gross = n, 0
        for p, available in asks:
            take = min(remaining, available)
            remaining -= take
            gross += p*take
        return None if remaining else gross

    gross = cost(q)
    check(_near(gross, price*q))
    check(gross + _fees(q, price, True, size) <= s["cash"]+1e-8)
    # One more lot must be unaffordable. If depth runs out even at a
    # potentially affordable size, an all-in purchase cannot be certified.
    more = q + lot
    top = asks[0][0]
    capacity = sum(n for _, n in asks)//lot*lot + lot
    check(capacity*top + _fees(capacity, top, True, size) > s["cash"]+1e-8)
    other = cost(more)
    if other is not None:
        check(other + _fees(more, other/more, True, size) > s["cash"]+1e-8)


def _outcome(s, b, r):
    if r["verdict"] in ("unknown", "unfilled"):
        check(r["net"] is None and r["returnPct"] is None and (r["verdict"] != "unfilled" or b is None))
        return
    check(b and r["exit"] == r["at"] and r["fill"] == b["at"] and r["due"] == b["at"]+60
          and r["at"] <= r["due"]+3 and r["qty"] == b["qty"] and _pos(r["price"]))
    check(r["key"] == s["key"] and r["instrument"] == s["instrument"])
    _fresh(r["at"], r["due"], r["quoteAt"], r["depthAt"])
    q = r["qty"]
    check(_paise(r["fee"]) == _booked(_fees(q, r["price"], False, s["slice"])))
    net = _booked(r["price"]*q-r["fee"]-b["debit"])
    check(_paise(r["net"]) == net and _near(r["returnPct"], net/b["debit"]))
    check(r["verdict"] == ("win" if net > 0 else "loss" if net < 0 else "flat"))


def _protect(rows, trades):
    by_purchase = {(t["t_in"], t["key"]): t for t in trades}
    check(len(by_purchase) == len(trades))
    counts, details, seen = Counter(), [], set()
    for leg in rows.values():
        a, b = leg["protect_open"], leg["protect_end"]
        ident = a["t_in"], a["key"]
        check(ident not in seen)
        seen.add(ident)
        signal, fill = leg.get("protect_signal"), leg.get("protect_fill")
        if signal:
            counts["triggers"] += 1
        if b["state"] == "unknown":
            counts["unknown"] += 1
            details.append(dict(id=a["id"], state="unknown", reason=b["reason"]))
            continue
        t = by_purchase[ident]
        check(t["qty"] == a["qty"] and t["fill_entry"] == a["entry"] and t["buy_fee"] == a["buyFee"]
              and t["src"] == a["src"] and t.get("trigger_t") == a.get("trigger_t") and t["fill_in"] == a["fillIn"]
              and t["fill_out"] == b["fillOut"] and t["fill_exit"] == b["exit"] and t["net_rs"] == b["baseNet"]
              and t["t_out"] == b["t_out"] and t["capital_after"] == round(a["cash"]+t["net_rs"], 2))
        check((t.get("exit_trigger_t") or t["t_out"]) == b["sellTrigger"])
        check(b["estimated"] == ("touch" in (t["fill_in"], t["fill_out"])))
        check(b["checks"] > 0 and b["state"] in ("filled", "unchanged"))
        q, px, debit, size = a["qty"], a["entry"], a["buyFee"], a["slice"]
        check(_units(size) and _units(a["lot"]) and q % a["lot"] == 0)
        check(_paise(debit) == _booked(_fees(q, px, True, size)))
        if not signal:
            check(not fill and b["state"] == "unchanged" and b["altNet"] == b["baseNet"] and b["delta"] == 0)
            counts["unchanged"] += 1
            continue
        z = signal
        check(fill and b["state"] == "filled" and z["at"] == z["altTrigger"] == fill["altTrigger"])
        check(z["segmented"] is fill["segmented"] is b["segmented"] is bool(b["futuresPauses"]))
        check(a["t_in"] <= z["segmentStart"] <= z["peakAt"] <= z["at"] and
              z["peak"] == z["segmentPeak"] and z["peakAt"] == z["segmentAt"])
        _fresh(z["at"], a["t_in"], z["quote"], z["depth"])
        retrace = min(1, (z["bestMove"]-z["move"])/z["bestMove"])
        retain = .35 + .35*retrace + .15*max(0, -(z["pressure"] or 0)/100)
        check(_paise(a["friction"]) == _booked(debit+_fees(q, px, False, size)+q*max(0, px-a["entryBid"])))
        check(z["peak"] > a["friction"] and 0 < retrace <= 1 and _near(retain, z["retain"])
              and _paise(z["floor"]) == _booked(max(0, z["peak"]*retain-.25*z["noise"]))
              and _paise(z["net"]) == _booked(q*(z["bid"]-px)-(debit+_fees(q, z["bid"], False, size)))
              and z["net"] <= z["floor"] and a["at"] <= z["peakAt"] <= z["at"])
        check(fill["at"] == fill["altOut"] <= z["at"]+3 and fill["at"] < b["sellTrigger"])
        _fresh(fill["at"], z["at"], fill["altSellQuote"], fill["altSellDepth"])
        check(all(b[k] == fill[k] for k in ("altTrigger", "altOut", "altExit", "altFees", "altNet",
                                               "altSellQuote", "altSellDepth")))
        fees = debit+_fees(q, fill["altExit"], False, size)
        check(_paise(b["altFees"]) == _booked(fees) and _paise(b["altNet"]) == _booked(q*(b["altExit"]-px)-fees))
        delta = _paise(b["altNet"]) - _paise(b["baseNet"])
        check(_paise(b["delta"]) == delta)
        lost = b["baseNet"] >= .20*q*px-1e-7 > b["altNet"]
        check(b["runnerLost"] is lost)
        details.append({k:b[k] for k in ("id", "state", "peak", "altTrigger", "altOut", "baseNet", "altNet",
                                           "delta", "runnerLost", "estimated", "segmented")})
        if b["segmented"]:
            counts["segmented"] += 1
            counts["segmentBetter"] += int(delta > 0)
            counts["segmentWorse"] += int(delta < 0)
            counts["segmentCut"] += int(lost)
            continue
        counts["matched"] += 1
        counts["estimated" if b["estimated"] else "sweeps"] += 1
        if not b["estimated"]:
            counts["sweepDeltaPaise"] += delta
        counts["runnerLost"] += int(lost)
        counts["lossAvoided"] += int(b["baseNet"] < 0 <= b["altNet"])
        counts["newLoss"] += int(b["altNet"] < 0 <= b["baseNet"])
        counts["better"] += int(delta > 0)
        counts["worse"] += int(delta < 0)
        counts["deltaPaise"] += delta
    check(seen <= set(by_purchase))
    counts["unknown"] += len(set(by_purchase)-seen)
    counts["purchases"] = len(trades)
    return dict(counts), details


def review(path, day, trades):
    """Validate both event streams in declared order. No buying or selling logic runs here."""
    opening, finish = None, None
    entries, controls, used, last, booked, waits, reasons = {}, [], set(), {}, {}, set(), Counter()
    previous, n, breaks, last_event = 0, 0, 0, 0
    for n, r in enumerate(_rows(path, require_newline=True), 1):
        k, t = r["kind"], r["at"]
        check(not finish and r["v"] == 1 and r["seq"] == n and r["day"] == day and
              _pos(t) and t >= previous and datetime.fromtimestamp(t, IST).date().isoformat() == day)
        if k == "finish":
            last_event = previous
        previous = t
        if n == 1:
            check(k == "start" and r["policy"] == POLICY and r["partial"] is False and
                  _pos(r["cash"]) and r["cash"] == r["settings"]["start"] and type(r["trial"]) is bool)
            opening = r
            continue
        if k == "finish":
            finish = r["summary"]
        elif k == "pair_wait":
            check(r["minute"] == datetime.fromtimestamp(t, IST).strftime("%H:%M") and r["minute"] not in waits)
            waits.add(r["minute"])
            check([b["book"] for b in r["books"]] == ["apex_edge", "spot_orb45"])
            for book, label in zip(r["books"], ("Pullback", "Opening range")):
                reasons[label+" · "+book["state"]] += 1
        elif k.startswith("protect_"):
            check(k in ("protect_open", "protect_signal", "protect_fill", "protect_end"))
            leg = booked.setdefault(r["id"], {})
            check(k not in leg and "protect_end" not in leg and (not leg) == (k == "protect_open"))
            if leg:
                check(all(r.get(f) == leg["protect_open"].get(f) for f in
                          ("key", "t_in", "qty", "entry", "buyFee", "lot", "slice", "instrument", "trigger_t", "src")))
            if k == "protect_fill":
                check("protect_signal" in leg)
            leg[k] = r
        else:
            check(r["trial"] is opening["trial"])
            if k == "fbBreak":
                breaks += 1
                controls.clear()
            elif k == "fbReject":
                check(bool(r["why"]))
            elif k in ("fbControl", "fbSignal"):
                check(r["id"] not in entries and r["cash"] == opening["cash"])
                _inspect_signal(r, controls, used, last)
                entries[r["id"]] = {"decision":r}
            elif k in ("fbFill", "fbResult"):
                u = entries[r["id"]]
                check("result" not in u)
                if k == "fbFill":
                    check("fill" not in u)
                    _buy(u["decision"], r)
                    u["fill"] = r
                else:
                    _outcome(u["decision"], u.get("fill"), r)
                    u["result"] = r
            else:
                raise ValueError("Unexpected event or interrupted journal")
    check(finish and finish["ended"] and finish["day"] == day and finish["at"] == previous and
          finish["minutes"] == len(waits) and not finish["partial"] and finish["trial"] is opening["trial"])
    check(all("result" in p for p in entries.values()))
    probes = []
    for u in entries.values():
        d, result = u["decision"], u["result"]
        if d["kind"] == "fbControl":
            continue
        paired = entries[d["control"]]["result"] if d["control"] else {}
        probes.append(dict(day=day, id=d["id"], control=d["control"], verdict=result["verdict"],
                           pct=result["returnPct"], controlPct=paired.get("returnPct"),
                           overlap=bool(result.get("overlap") or paired.get("overlap"))))
    closing = finish["entry"]
    check(closing["counts"]["signals"] == len(probes) and closing["counts"]["matched"] == len(used)
          and closing["counts"]["controls"] == len(entries)-len(probes) and not closing["waiting"])
    exits, details = _protect(booked, trades)
    check(finish["exit"]["opened"] == len(booked) and
          finish["exit"]["matched"] == exits.get("matched", 0)+exits.get("segmented", 0))
    after_close = finish.get("afterCloseGaps", 0)
    check(all(type(n) is int and n >= 0 for n in (finish["broken"], after_close)))
    if after_close:
        final, gap = finish.get("finalizedAt"), finish.get("firstAfterCloseGap")
        check(_pos(final) and _pos(gap) and max(last_event, _time(day, "15:30")) <= final < gap <= previous)
    clean = (not breaks and not finish["broken"] and bool(opening.get("build")) and
             _time(day, "09:15")-2 <= opening["at"] <= _time(day, "09:15")+5 and
             previous >= _time(day, opening["close"])-5)
    check(isinstance(opening["method"], str) and len(opening["method"]) == 24)
    return dict(day=day, policy=POLICY, method=opening["method"], clean=clean, events=n,
                trial=opening["trial"], build=opening["build"], afterCloseGaps=after_close,
                proof=opening["proof"], cash=opening["cash"], settings=opening["settings"], signals=probes, positions=details, exits=exits,
                minutes=len(waits), states=dict(reasons), refused=closing["refused"], counts=closing["counts"])


def _assess(cohort, incomplete):
    counts = Counter(r["verdict"] for r in cohort)
    priced = [r for r in cohort if _number(r["pct"]) and _number(r["controlPct"])]
    pairs = [r for r in priced if not r["overlap"]]
    missing, overlapping = len(cohort)-len(priced), len(priced)-len(pairs)
    summary = dict(enrolled=len(cohort), paired=len(pairs), missing=missing, overlapping=overlapping,
                   counts=dict(counts), status="Collecting")
    if incomplete:
        summary["status"] = "Inconclusive · interrupted evidence"
    elif len(cohort) == 30:
        if len(pairs) != 30:
            summary["status"] = f"Inconclusive · {missing} missing prices, {overlapping} overlapping pairs"
        else:
            returns = [r["pct"] for r in pairs]
            gaps = [r["pct"]-r["controlPct"] for r in pairs]
            best = gaps.index(max(gaps))
            values = (fmean(returns), fmean(gaps), fmean(returns[:best]+returns[best+1:]),
                      fmean(gaps[:best]+gaps[best+1:]))
            summary.update(status="Eligible for a separate account test" if min(values) > 0 else "No entry advantage",
                           meanPct=values[0], meanDifference=values[1], trimmedPct=values[2], trimmedDifference=values[3])
    return summary


def close_studies(data, snapshot, paths, previous, evidence):
    """Take the first 30 signals on verified days, including every unknown outcome."""
    day = snapshot["day"]
    if day < FIRST:
        return
    prior = previous.get("study253", {})
    proof = prior.get("proof")
    frozen = list(prior.get("first30", []))
    check(len(frozen) <= 30)
    before = len(frozen)
    broken = prior.get("interrupted", False)
    excluded = True
    mark = prior.get("mark") if proof else snapshot.get("mark")
    ledger = snapshot["accounts"].get("conductor", {})
    account_ok = (ledger.get("valid") and not ledger.get("coverage_issues") and
                  not snapshot.get("issues") and snapshot.get("mark") and len(paths) == ledger.get("trades"))
    path = Path(data) / "evidence" / f"decisions-{day}.jsonl"
    metrics = evidence.setdefault("metrics", [])
    totals = Counter(prior.get("exits", {}) if snapshot.get("mark") == previous.get("mark") else {})
    cash = prior.get("cash")
    method = prior.get("method")
    try:
        check(account_ok, "Lead account incomplete or unverified")
        report = review(path, day, paths)
        evidence.setdefault("detail", {})["decisions253"] = report
        if cash is None or not proof:
            cash = report["cash"]
            method = report["method"]
        # An interrupted session can be skipped. Mixing methods, capital or
        # trading versions in the same prospective study remains forbidden.
        if (method != report["method"] or cash != report["cash"] or report["trial"] != bool(proof)
                or proof != report["proof"] or (proof and before < 30 and mark != snapshot["mark"])):
            if proof and before < 30:
                broken = True
            raise ValueError("Study identity changed")
        if not report["clean"]:
            evidence.setdefault("issues", []).append("Decision evidence is partial. This day is excluded from the entry test.")
        a, v = report["counts"], report["exits"]
        totals.update(v)
        why = ", ".join(f"{k} × {n}" for k,n in Counter(report["refused"]).most_common(3)) or "No refusals logged"
        waiting = ", ".join(f"{k} × {n}" for k,n in Counter(report["states"]).most_common(3))
        metrics.extend([
            dict(label="Idle observations · today", value=f'{report["minutes"]} idle minute samples',
                 note=(waiting or "No visible wait reasons")+". Published book states only."),
            dict(label="Failed breaks · today", value=f'{a["breaches"]} breaks · {a["recoveries"]} recoveries · {a["signals"]} signals',
                 note=("Prospective observations. " if report["trial"] else "Calibration only. ")+why),
            dict(label="Earlier exits · today", value=f'{v.get("matched",0)} alternatives · {v.get("unchanged",0)} unchanged · {v.get("unknown",0)} unknown',
                 note=f'{v.get("segmented",0)} after interruptions tracked separately. '
                      f'{v.get("estimated",0)} matched comparisons use a best-price estimate. '
                      f'{v.get("sweeps",0)} use full depth on both original legs. Deltas are separate from account profit.')])
        # Both horizon observations must be demonstrated on the same clean
        # closed day before admission begins, never retroactively on that day.
        op = snapshot.get("opportunity234", {})
        # Admission tests that the recorder worked on a verified purchase.
        # Gaps elsewhere are reported separately and never earn trial credit.
        if (report["clean"] and not proof and op.get("starts")==1 and op.get("build") and op["build"] == report["build"]
                and op.get("settings") == report["settings"] and op.get("paired_horizons", 0) > 0
                and op["due"] >= op["measured"] >= 2 * op["paired_horizons"]):
            proof = day
        elif report["clean"] and proof and before < 30 and not broken:
            frozen.extend(report["signals"][:30-before])
        excluded = not report["clean"] or broken
    except (ValueError, OSError, TypeError, KeyError, IndexError, ArithmeticError, AttributeError) as exc:
        evidence.setdefault("issues", []).append(f"Decision journal unavailable or inconsistent ({type(exc).__name__}). Results withheld.")
    summary = _assess(frozen, broken)
    excluded_days = prior.get("excludedDays", 0) + int(excluded and before < 30)
    snapshot["study253"] = dict(policy=POLICY, method=method, proof=proof, cash=cash, mark=mark,
                                excluded=excluded, excludedDays=excluded_days,
                                first30=frozen, interrupted=broken, exits=dict(totals), summary=summary)
    skipped = f"Excluded sessions: {excluded_days}. " if excluded_days else ""
    metrics.append(dict(label="Entry test · first 30", value=f'{len(frozen)}/30 enrolled · {summary["paired"]} complete pairs',
                        note=skipped+(summary["status"]+f' · both horizons verified {proof}. No automatic promotion.' if proof
                              else "Calibration. Waiting for both 60 and 180 second bids on a verified ledger.")))
    if totals.get("purchases"):
        metrics.append(dict(label="Protection · same trading version",
                            value=f'{totals["lossAvoided"]} losses avoided · {totals["newLoss"]} new losses · {totals["runnerLost"]} runners cut',
                            note=f'{totals["better"]} better, {totals["worse"]} worse, {totals["unknown"]} unknown. '
                                 f'Matched differences sum to ₹{totals["deltaPaise"]/100:+,.2f} on original quantities. '
                                 f'Full-depth subset ₹{totals["sweepDeltaPaise"]/100:+,.2f}. '
                                 'These differences exclude changes to later cash and lots.'))
    if totals.get("segmented"):
        metrics.append(dict(label="After a futures gap · observations only",
                            value=f'{totals["segmentBetter"]} better · {totals["segmentWorse"]} worse · {totals["segmentCut"]} runners cut',
                            note="Separate from the uninterrupted comparison. Each trigger used only prices since fresh data returned."))
