"""Daily and rolling review. Invoked by the after-close scorecard, never by a market task.

Inputs are already recorded decisions and aggregate reports. Missing observations
are not flat trades. The small gateway view contains no raw journals or account paths.
"""
from datetime import date, datetime, timedelta, timezone
import json
from statistics import fmean, median

from apex import book_names
from . import evolution_round as cycle
from . import ideas

IST = timezone(timedelta(hours=5, minutes=30))
MAX_VIEW = 192 * 1024
LIVE = "conductor"


def _clean_day(day):
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("Expected an ISO trading date")


def _money(x):
    return f"₹{x:+,.2f}" if x is not None else "unavailable"


def _sum(rows, key):
    return sum(r.get(key) or 0 for r in rows)


def _view(day, a):
    usable = a.get("valid") is True
    return dict(day=day, name="Live paper account", valid=usable,
                **{k: a.get(source) if usable else None for k, source in [
                    ("net_rs", "net_rs"), ("won", "won"), ("lost", "lost"), ("trades", "trades"),
                    ("depth_trades", "full_depth_trades"), ("drawdown_rs", "max_drawdown_rs"),
                    ("runners", "runners"), ("giveback_rs", "giveback_rs")]})


def _summary(base, day):
    rec = cycle.read(base / "days" / (day + ".json"))
    if rec.get("day") != day or rec.get("schema") != 1:
        return {}
    digest = rec.pop("digest", None)
    if not digest or digest != cycle._digest(rec):
        return {}
    return rec


def _attach_trade_evidence(cases, trades):
    """Never join by rounded clock time or infer an entry grade from a later sample."""
    by_id = {(t["book"], t["contract"], t["filled_at"]): t for t in trades if "filled_at" in t}
    for case in cases:
        key = case.pop("identity", None)
        if not key:
            continue
        t = by_id.get(key)
        if not t or t.get("net") is None or round(t["net"], 2) != case["impact_rs"]:
            case["detail"] += " Matching observer evidence unavailable."
            continue
        stages = [t.get(k) or "unavailable" for k in ("before", "fill", "sale")]
        odds = f"{t['probability']:.1f}%" if t.get("probability") is not None else "unavailable"
        case["detail"] += (f" Before trigger · {stages[0]}. At fill · {stages[1]}. At exit · {stages[2]}."
                           f" The book's past win rate · {odds}.")
        high = t.get("full_bid_peak")
        if high is None:
            case["detail"] += " No verified full-size bid samples."
        else:
            case["detail"] += (f" Highest observed net at full-size bids · {_money(high)} at {t['peak_at']} "
                               f"({t['bid_samples']} samples). A sample is not a guaranteed fill.")
            # A few seconds a few rupees above cost is noise. A reversal is a real profit given back.
            if t["net"] < 0 and high >= .05 * (case.get("paid_rs") or float("inf")):
                case["kind"] = "Reversal"


LEAK_KEYS = ("entry_rs", "exit_rs", "charges_rs", "losers_rs", "giveback_rs", "idle_min", "far_buys")
LEAK_SHORT = {"entry_rs": "Buy price", "exit_rs": "Sale price", "charges_rs": "Charges", "giveback_rs": "Given back"}
HEALTH = {"slow_pct": "Slow engine cycles (%)", "worst_ms": "Slowest engine cycle (ms)",
          "gaps": "Readings that arrived late", "age_rejected": "Readings refused as too old",
          "observers": "Reading service restarts", "blackout_min": "Minutes with no prices"}


def _leak_day(accounts, evidence):
    """The live account's measured costs today. None where the record cannot say."""
    leaks = dict.fromkeys(LEAK_KEYS)
    leaks.update(accounts.get("details", {}).get("leaks") or {})
    trade = evidence.get("detail") or {}
    marked = [t for t in trade.get("trade_evidence", []) if t.get("net") is not None and t.get("full_bid_peak") is not None]
    if marked:
        leaks["giveback_rs"] = round(sum(max(0.0, t["full_bid_peak"] - t["net"]) for t in marked if t["net"] > 0), 2)
    funnel = trade.get("funnel") or {}
    if "quiet_minutes" in funnel:
        leaks["idle_min"] = funnel["quiet_minutes"]
    return leaks


def _health_day(evidence):
    trade = evidence.get("detail") or {}
    perf, obs, funnel = trade.get("performance") or {}, trade.get("observer") or {}, trade.get("funnel") or {}
    counters = obs.get("counter_max") or {}
    return dict(slow_pct=round(100.0 * perf["over300"] / perf["cycles"], 2) if perf.get("cycles") else None,
                worst_ms=perf.get("worst_ms"), gaps=counters.get("gaps"), age_rejected=counters.get("ageRejected"),
                observers=max(0, obs["workers"] - 1) if obs.get("workers") else None,
                blackout_min=funnel.get("blackout"))


def _leaks(recent):
    """Totals over the reviewed sessions where the live account reconciled: what each leak cost."""
    days = [d for d in recent if d.get("live", {}).get("valid") and d.get("leaks")]
    total = {}
    for key in LEAK_KEYS:
        values = [d["leaks"][key] for d in days if d["leaks"].get(key) is not None]
        if values:
            total[key] = round(sum(values), 2)
    return total, len(days)


def _health(recent):
    """Today against the middle of the earlier reviewed days. A notice only when clearly worse."""
    today, notes, rows = recent[-1].get("health") or {}, [], []
    for key, label in HEALTH.items():
        now = today.get(key)
        if now is None:
            continue
        before = [d["health"][key] for d in recent[:-1] if (d.get("health") or {}).get(key) is not None]
        usual = median(before) if len(before) >= 3 else None
        rows.append(dict(label=label, value=f"{now:,.2f}".rstrip("0").rstrip("."),
                         note=(f"Usual over the last {len(before)} reviewed days · {usual:,.2f}".rstrip("0").rstrip(".")
                               if usual is not None else f"{len(before)} earlier days recorded · three are needed to compare.")))
        if usual is not None and now > max(1.5 * usual, usual + 1):
            notes.append(f"{label} · {now:,.1f} today against a usual {usual:,.1f}. Check the machine before the next session.")
    return rows, notes


def _petitions(r, recent):
    """The research list comes from the ideas ledger, ranked by what each measured leak cost.
    Ideas already tested and closed are counted, never listed as new."""
    total, days = _leaks(recent)
    left = r["sessions"] - r["done"]
    following = ("A successor is registered. Its accounts must be built before it starts."
                 if r["next_registered"] else
                 "No next round is registered. The same challengers run again unless one is registered before the last session.")
    queue = [dict(name="This round", status="Round over · read the result" if not left else f"Sessions left · {left}",
                  why=following,
                  measure=f"Six tests on at least {r.get('clean_days_needed', '—')} fully recorded sessions. "
                          "A pass is a candidate: it must be ahead again in the next round before you are asked to switch.")]
    queue += ideas.queue(total, days)
    for f in ideas.followups([(d["day"], d.get("leaks") or {}) for d in recent]):
        queue.append(dict(name="Did it work · " + f["idea"], status=f"{f['figure']} · {f['before']:,.0f} → {f['after']:,.0f} a session",
                          why=f"In use since {f['since']}", id=f["id"],
                          measure=f"{f['days_before']} sessions before, {f['days_after']} since. Descriptive; other things changed too."))
    done = ideas.closed()
    queue.append(dict(name=f"Already tested and closed · {len(done)}", status="Not tested again",
                      why=" · ".join(x["name"] for x in done[:40]),
                      measure="Each has its result and document in the ideas ledger (apex/conductor/ideas.py)."))
    return queue


def _weekly(reviews):
    """Five closed-session reviews including missing observations, never an account sum across books."""
    recent = reviews[-5:]
    live = [d["live"] for d in recent if d.get("live", {}).get("valid")]
    if not live:
        return ["No reconciled live closes in the latest review window."]
    net = sum(x["net_rs"] for x in live)
    lines = [f"Last {len(recent)} reviewed sessions · {len(live)} reconciled · {_money(net)} net across daily resets.",
             f"{sum(x['trades'] for x in live)} trades · {sum(x['runners'] for x in live)} net runners of 20% or more · "
             f"both sides priced from depth on {sum(x['depth_trades'] for x in live)}."]
    comparison = reviews[-10:]
    if len(comparison) == 10:
        marks = {x.get("mark") for x in comparison}
        if (len(marks) == 1 and None not in marks and all(
                x["live"].get("valid") and not x.get("issues") and
                not x.get("accounts", {}).get(LIVE, {}).get("coverage_issues") for x in comparison)
                and [x["day"] for x in comparison] == cycle.window(comparison[-1]["day"])[1][-10:]):
            prior = [x["live"] for x in comparison[:5]]
            lines.append(f"Versus preceding five reviews · net change {_money(net - _sum(prior, 'net_rs'))} · "
                         f"losing days {sum(x['net_rs'] < 0 for x in prior)} → {sum(x['net_rs'] < 0 for x in live)} · "
                         f"trades {_sum(prior, 'trades')} → {_sum(live, 'trades')}. Descriptive only.")
        else:
            lines.append("Five-on-five change withheld · needs ten covered sessions under the same rules.")
    cases = [dict(c, day=d["day"]) for d in recent if d.get("live", {}).get("valid")
             for c in d.get("cases", []) if isinstance(c.get("impact_rs"), (int, float))]
    for heading, sign, category in [("Live losses", -1, "Loss"), ("Live runners", 1, "Runner"),
                                    ("Profitable bid to losing close", -1, "Reversal"),
                                    ("Other accounts outside live holds · gains", 1, "Other account"),
                                    ("Other accounts outside live holds · losses", -1, "Other account")]:
        kinds = {"Other account","Other runner"} if category == "Other account" else {category}
        large = sorted((c for c in cases if c["kind"] in kinds and sign * c["impact_rs"] > 0),
                       key=lambda c: sign * c["impact_rs"], reverse=True)[:3]
        if large:
            lines.append(heading + " · " + " | ".join(
                f"{c['day'][5:]} {c['title']} {_money(c['impact_rs'])}" for c in large))
    return lines


def _sources(recent):
    """Entry regime and source are observations. This table does not choose entries."""
    groups = {}
    for rec in recent:
        if not rec.get("live", {}).get("valid"):
            continue
        for s in rec.get("sources", []):
            groups.setdefault((s["name"], s["regime"]), []).append(s)
    rows = []
    for (name, regime), g in sorted(groups.items(), key=lambda pair: -_sum(pair[1], "trades")):
        n, won, runners = (_sum(g, k) for k in ("trades", "won", "runners"))
        peak = _sum(g, "peak_known")
        stalled = f"{_sum(g, 'non_movers')}/{peak}" if peak else "unknown"
        rows.append(dict(label=f"{name} · {regime.lower()}", value=f"{_money(_sum(g, 'net_rs'))} · {won}/{n} wins",
                         note=f"Sessions · {len(g)}. Net runners · {runners}. Depth on both sides · {_sum(g, 'full_depth_trades')}. "
                              f"Never above cost on recorded prints over at least one minute · {stalled}."))
    return rows


def _learning(recent, today):
    """Descriptive performance only. A calibration reference sees strictly earlier sessions."""
    rows, previous = [], {}
    measures, calibration = [], []
    version = today.get("score_version")
    for d in recent:
        if not d.get("live", {}).get("valid"):
            continue
        for trade in d.get("trade_evidence", []):
            net, p, book = trade.get("net"), trade.get("probability"), trade.get("book")
            if net is None:
                continue
            if version and d.get("score_version") == version:
                rows.append(trade)
            if d["day"] < today["day"]:
                previous.setdefault(book, []).append(int(net > 0))
            elif p is not None and book in previous:
                # Laplace smoothing. Today's wins never update their own reference.
                hist = previous[book]
                baseline = (1 + sum(hist)) / (2 + len(hist))
                hit = int(net > 0)
                calibration.append(((p / 100 - hit) ** 2, (baseline - hit) ** 2))
    if calibration:
        model, base = map(fmean, zip(*calibration))
        measures.append(dict(label="Book's past win rate vs its own earlier days", value=f"{model:.3f} vs {base:.3f}",
                             note=f"Error on {len(calibration)} closes today; a coin toss scores 0.250, lower is better. "
                                  "Neither figure differs from trade to trade, so this is a check of the record, not a forecast."))
    for key in sorted({k for x in rows for k in x.get("points", {})}):
        groups = [[r["net"] for r in rows if (r["points"].get(key) or 0) * sign > 0] for sign in (1, -1)]
        if not any(groups):
            continue
        label = {"combined": "Combined grade", "anchor": "AVWAP", "stocks": "Nifty 50", "structure": "S/R",
                 "flow": "Order flow", "position": "Open interest", "sellers": "Seller pressure"}.get(key, key)
        show = lambda group: f"{_money(fmean(group))} ({len(group)})" if group else "—"
        measures.append(dict(group="score_history", name=label, for_net=show(groups[0]), against_net=show(groups[1]),
                             label=f"{label} · prior to trigger", value=f"For {show(groups[0])} · Against {show(groups[1])}",
                             note="Mean booked net per trade and count. Up to 20 reviewed sessions with matching score version. Descriptive, overlapping signals."))
    return measures


def _shadow_history(recent):
    series = {}
    for d in recent:
        for row in d.get("shadow", []):
            # A day on which the rule changed no trade says nothing about the rule.
            if isinstance(row.get("delta_rs"), (float, int)) and row.get("status") != "No effect":
                series.setdefault(row["name"], []).append(row["delta_rs"])
    result = []
    for row in recent[-1].get("shadow", []):
        diff = series.get(row["name"], [])
        note = row.get("note", "")
        if diff:
            note += (f" · Last {len(recent)} reviews, {len(diff)} with a different trade · {sum(v>0 for v in diff)} ahead, "
                     f"{sum(v<0 for v in diff)} behind · {_money(sum(diff))} total difference."
                     + (" Too few days to read." if len(diff) < 8 else ""))
        result.append(dict(row, note=note))
    return result


def _history(base, day):
    archive = []
    for path in sorted((base / "closed").glob("????-??-??.json"))[-24:]:
        if path.stem >= day:
            continue
        r = cycle.read(path)
        if (r.get("over") is True and r.get("last_day") == path.stem
                and isinstance(r.get("incomplete"), bool) and isinstance(r.get("passed"), list)
                and all(isinstance(v, str) for v in [r.get("from"), r.get("name"), *r["passed"]])):
            passed = ", ".join(map(book_names.short, r["passed"]))
            verdict = ("Review " + passed if passed else "No eligible pass")
            if r["incomplete"]:
                verdict += " · gaps"
            archive.append({"name": r["name"], "from": r["from"], "to": path.stem, "decision": verdict})
        else:
            archive.append({"name": "Archived comparison", "from": "", "to": path.stem,
                            "decision": "Unreadable record · check the archive"})
    return archive


def _finish_missed_windows(base, spec):
    """A missing closing date is itself a finding. Keep the gap visible across restarts."""
    cursor = date.fromisoformat(spec["from"])
    while cursor.isoformat() > cycle.rounds.ROUNDS[0]["from"]:
        prev, dates = cycle.window((cursor - timedelta(days=1)).isoformat())
        if not dates or len(dates) != prev["sessions"] or prev["from"] >= cursor.isoformat():
            break
        path = base / "closed" / (dates[-1] + ".json")
        if path.exists():
            break
        report = cycle.assess(prev, dates, {d: _summary(base, d) for d in dates})
        cycle.write(path, report)
        cursor = date.fromisoformat(prev["from"])


def _previous_passed(base, spec):
    """Challengers that passed the round before this one. A pass twice running is a confirmation."""
    if spec["from"] <= cycle.rounds.ROUNDS[0]["from"]:
        return []
    _, dates = cycle.window((date.fromisoformat(spec["from"]) - timedelta(days=1)).isoformat())
    earlier = cycle.read(base / "closed" / (dates[-1] + ".json")) if dates else {}
    return [a for a in earlier.get("passed", []) if isinstance(a, str)]


def _check_account_card(card, accounts):
    """Any conflict with the independently built nightly ledger invalidates that comparison."""
    present = {row.get("account") for row in card.get("today", [])}
    for name, a in accounts.items():
        # The legacy report intentionally omits idle non-primary journals.
        if a.get("valid") and name not in present and (a["trades"] or name == LIVE):
            a.update(valid=False, reasons=["Missing account in the nightly scorecard"])
    for row in card.get("today", []):
        a = accounts.get(row.get("account"))
        if not a or not a.get("valid"):
            continue
        if (row.get("bad_lines") or row.get("still_open") or row.get("estimated") or row.get("repeated")
                or not row.get("true_fill") or not row.get("has_journal")
                or any(row.get(k) != a.get(k) for k in ("net_rs", "trades", "won", "lost"))):
            a.update(valid=False, reasons=[*a.get("reasons", []), "Nightly ledger disagrees or is incomplete"])


def _daily(data, card, spec, dates, late=False):
    from . import evolution_accounts, evolution_evidence
    day = card["day"]
    warnings = []
    try:
        accounts = evolution_accounts.analyze(data, day, participants=[spec["live"], *spec["challengers"]])
    except Exception as exc:
        accounts = dict(accounts={}, issues=[f"Account reconciliation unavailable ({type(exc).__name__})"])
    try:
        evidence = evolution_evidence.analyze(data, day)
    except Exception as exc:
        evidence = dict(issues=[f"Signal evidence unavailable ({type(exc).__name__})"])
    if dates:
        try:
            mark, warnings = cycle.verify_open(data, spec, day, late=late)
        except Exception:
            mark, warnings = None, ["Unable to verify the launch version"]
    else:
        mark = None
    ledger = accounts.get("accounts", {})
    original_valid = {name for name, row in ledger.items() if row.get("valid")}
    _check_account_card(card, ledger)
    conflicts = sorted(name for name in original_valid if not ledger[name]["valid"])
    if conflicts:
        accounts.setdefault("issues", []).append("Ledger conflicts · " + ", ".join(conflicts) +
                                                 ". Refusal comparisons withheld.")
        accounts.get("details", {}).pop("refusals", None)
    if not ledger.get(LIVE, {}).get("valid"):
        accounts["cases"] = []
        accounts["highlights"] = []
        accounts["metrics"] = [x for x in accounts.get("metrics", []) if x.get("label") == "Books recorded"]
        evidence["highlights"] = []
    trade = evidence.get("detail") or {}
    _attach_trade_evidence(accounts.get("cases", []), trade.get("trade_evidence", []))
    snapshot = dict(schema=1, day=day, mark=mark, issues=warnings, accounts=ledger,
                    live=_view(day, ledger.get(LIVE, {})), cases=accounts.get("cases", []),
                    sources=accounts.get("details", {}).get("sources", []),
                    shadow=accounts.get("shadow", []), score_version=trade.get("score_version"),
                    trade_evidence=trade.get("trade_evidence", []),
                    leaks=_leak_day(accounts, evidence), health=_health_day(evidence))
    if late:
        snapshot["late"] = True
    reason = cycle.rebaselines(data).get(day)
    if reason and dates:
        snapshot["rebaseline"] = reason
    return snapshot, accounts, evidence


def _project(base, card, r, recent, accounts, evidence):
    day, a = card["day"], accounts.get("accounts", {}).get(LIVE, {})
    r = dict(r, history=_history(base, day))
    health_rows, health_notes = _health(recent)
    gaps = accounts.get("coverage_issues", [])
    if len(gaps) > 2:
        gaps = gaps[:2] + [f"{len(gaps) - 2} more account journals with the same kind of gap."]
    issues = (r["issues"][:3] + health_notes + cycle.register_notes(day) + accounts.get("issues", [])
              + gaps + evidence.get("issues", []))
    if not a.get("valid"):
        issues = ["Live ledger incomplete. The result is withheld.", *a.get("reasons", []), *issues]
    if r.get("incomplete"):
        issues.insert(0, f"Too few fully recorded sessions · {r['eligible_days']} of the {r['clean_days_needed']} needed. No challenger can be named.")
    elif r.get("dropped_days"):
        issues.insert(0, f"{r['dropped_days']} session(s) left out of the count for incomplete records · "
                         f"{r['eligible_days']} counted, {r['clean_days_needed']} needed by the end.")
    for moved in r.get("rebaselined", []):
        issues.append("Trading rules changed on purpose · " + moved)
    trade = evidence.get("detail", {})
    highlights = evidence.get("highlights", []) + list(reversed(accounts.get("highlights", [])))
    if r["over"]:
        named = ", ".join(map(book_names.short, r["passed"]))
        confirmed = ", ".join(map(book_names.short, r.get("confirmed", [])))
        highlights.insert(0, "Round closed. " + (
            f"Ahead in two rounds running · {confirmed}. Your decision whether to switch." if confirmed else
            f"Candidate · {named}. It must be ahead again in the next round before a switch is worth considering." if named else
            "No challenger passed. The live account stays.") + " The next round starts on the next session.")
    elif r["sessions"] - r["done"] <= cycle.rounds.WARN_LAST and not r["next_registered"]:
        highlights.insert(0, "No new comparison registered. Unless one is prepared before the boundary, the same policies will run again on fresh dates.")
    if r["continuation"]:
        highlights.insert(0, "Fresh confirmation window using the same registered alternatives. No strategy was promoted.")
    if r["done"] == 0:
        highlights.append("Pre-round observations only. These trades do not count toward Round 1.")
    metrics = accounts.get("metrics", []) + evidence.get("metrics", [])
    if a.get("valid"):
        lead = next((x for x in card.get("today", []) if x.get("account") == LIVE), {})
        costs = lead.get("costs")
        if costs and not costs.get("unknown"):
            metrics.insert(0, dict(label="Rule result to booked net", value=f"{_money(costs['rule_rs'])} → {_money(a['net_rs'])}",
                                   note=f"Fill difference {_money(costs['fills_rs'])} · charges {_money(costs['charges_rs'])}."))
        flat = accounts.get("details", {}).get("outside_holds", {})
        if flat.get("distinct"):
            middle = f" Middle result {flat['median_pct']:+.1f}% of the money used." if flat.get("median_pct") is not None else ""
            highlights.insert(1, f"While the account was flat, other accounts traded at {flat['distinct']} moments · "
                                 f"{flat['positive']} up, {flat['negative']} down.{middle} One signal copied by many accounts counts once.")
        obs = trade.get("observer", {})
        if obs.get("sampled_drawdown_rs") is not None:
            highlights.insert(2, f"Largest observed fall including open positions · at least ₹{obs['sampled_drawdown_rs']:,.2f}. "
                                 "The booked figure uses closed trades only.")
        leak, n_days = _leaks(recent)
        if leak:
            order = sorted(((k, v) for k, v in leak.items() if k.endswith("_rs") and k != "losers_rs"), key=lambda kv: -kv[1])
            metrics.insert(1, dict(label=f"Where money leaked · {n_days} reviewed session{'s' if n_days != 1 else ''}",
                                   value=" · ".join(f"{LEAK_SHORT[k]} {_money(-v)}" for k, v in order[:3]),
                                   note=" · ".join(f"{ideas.LEAKS[k]} {_money(-v) if k.endswith('_rs') else format(v, ',.0f')}"
                                                   for k, v in leak.items()) + ". Measured on the live account's own booked trades."))
    if not a.get("valid"):
        metrics = [m for m in metrics if m["label"] not in ("Book's past win rate at entry", "Sampled intraday drawdown")]
    if a.get("valid"):
        refusals = accounts.get("details", {}).get("refusals", [])
        for group in sorted(refusals, key=lambda x: -x["total"])[:12]:
            metrics.append(dict(label=f"Blocked · {book_names.short(group['account'])} · {group['reason']}",
                                value=f"{group['total']} refused · {group['won']} positive · {group['lost']} negative",
                                note=f"{group['mixed']} mixed or flat, {group['unknown']} unmatched. Other accounts with the same "
                                     "source, contract and trigger only. Their exits and capital can differ."))
    return dict(schema=1, day=day, generated=datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST"),
                live=recent[-1]["live"], round=r, highlights=highlights, issues=list(dict.fromkeys(issues)),
                metrics=metrics + health_rows + _learning(recent, recent[-1]) + _sources(recent),
                scores=evidence.get("scores", []) if a.get("valid") else [],
                cases=accounts.get("cases", []), shadow=_shadow_history(recent), next=_petitions(r, recent),
                weekly=_weekly(recent), trend=[d["live"] for d in recent])


def publish(data, card):
    """Persist a dated report and validated rollup. Publish latest last, never regress on a backfill."""
    day = card["day"]
    _clean_day(day)
    base = cycle.folder(data)
    spec, dates = cycle.window(day)
    if dates and dates[-1] != day:
        raise ValueError("No scheduled trading session on this date")
    latest = base / "latest.json"
    newest = max([str(cycle.read(latest).get("day") or ""),
                  *(p.stem for f in ("days", "reviews", "closed") for p in (base / f).glob("????-??-??.json"))])
    # A session whose review never ran (early stop, power cut, timeout) may be filled in later from its
    # intact journals, once. A day that already has a record is never rewritten from a later date.
    late = day < newest
    if late and ((base / "days" / (day + ".json")).exists() or not dates):
        raise ValueError("Refusing to replace sealed history with a backdated review")
    snapshot, accounts, evidence = _daily(data, card, spec, dates, late=late)
    if dates:
        previous = _summary(base, day)
        if previous.get("mark") and not previous.get("issues"):
            if snapshot.get("issues") or any(previous.get(k) != snapshot.get(k) for k in ("mark", "accounts")):
                raise ValueError("Conflicting settings or account evidence for an already recorded day")
        elif not previous and (base / "days" / (day + ".json")).exists():
            raise ValueError("Damaged session record requires independent review")
        elif previous.get("issues"):
            # A day once found faulty is not made clean by running the review again.
            snapshot["issues"] = list(dict.fromkeys([*previous["issues"], *snapshot["issues"]]))
    records = {d: _summary(base, d) for d in dates[:-1]}
    records[day] = snapshot
    r = cycle.assess(spec, dates, records)
    if dates:
        _finish_missed_windows(base, spec)
        r["confirmed"] = [a for a in r["passed"] if a in _previous_passed(base, spec)]
    prior = [p.stem for p in (base / "days").glob("????-??-??.json") if p.stem < day]
    recent = [record for d in sorted(prior)[-19:] if (record := _summary(base, d))]
    recent.append(snapshot)
    view = _project(base, card, r, recent, accounts, evidence)
    if len(json.dumps(view, ensure_ascii=False, allow_nan=False).encode()) + 2 > MAX_VIEW:
        raise ValueError("Progress projection too large")
    cycle.write(base / "reviews" / (day + ".json"),
                dict(dashboard=view, details=accounts.get("details", {}), evidence=evidence.get("detail", {}), round=r))
    cycle.write(base / "days" / (day + ".json"), dict(snapshot, digest=cycle._digest(snapshot)))
    if r["over"]:
        cycle.write(base / "closed" / (day + ".json"), r)
    if day >= newest:
        cycle.write(latest, view)
    return r, view


def missed_days(data, day):
    """Sessions of DAY's round before DAY that have no review record yet, oldest first."""
    base = cycle.folder(data)
    _, dates = cycle.window(day)
    return [d for d in dates[:-1] if not (base / "days" / (d + ".json")).exists()]


def saved_round(data, day):
    """Read the verified result if available. Never silently claim a pass on journal summaries alone."""
    base = cycle.folder(data)
    rec = cycle.read(base / "reviews" / (day + ".json"))
    dashboard, result = rec.get("dashboard"), rec.get("round")
    if not isinstance(dashboard, dict) or dashboard.get("day") != day or not isinstance(result, dict):
        return None
    spec, dates = cycle.window(day)
    if not dates or dates[-1] != day:
        return None
    verified = cycle.assess(spec, dates, {d: _summary(base, d) for d in dates})
    # The list of proposals is editable. It is outside an active comparison's decision.
    verified["confirmed"] = result.get("confirmed", [])
    return verified if cycle._digest(verified) == cycle._digest(dict(result, next=verified["next"])) else None
