"""Daily and rolling review. Invoked by the after-close scorecard, never by a market task.

Inputs are already recorded decisions and aggregate reports. Missing observations
are not flat trades. The small gateway view contains no raw journals or account paths.
"""
from datetime import date, datetime, timedelta, timezone
import json
import ast
import hashlib
from statistics import fmean, median

from pathlib import Path
from apex import book_names
from . import evolution_round as cycle
from . import ideas

IST = timezone(timedelta(hours=5, minutes=30))
MAX_VIEW = 192 * 1024
LIVE = cycle.rounds.ROUNDS[0]["live"]


def _review_sources():
    here = Path(__file__).parent
    return sorted([*here.glob("evolution*.py"), here/"ideas.py", here/"rounds.py", here/"scorecard.py",
                   here/"premium_review.py", here/"calibration234.py", here/"opportunity234.py",
                   here/"challenge254.py"])


def _review_witness():
    """After-close only. Catch edits or modules added during the calculation before sealing it."""
    return {p.name: hashlib.sha256(p.read_bytes()).digest() for p in _review_sources()}


def _review_version():
    """Identify the after-close calculations separately from market logic and UI wording."""
    return cycle._digest({p.name: hashlib.sha256(ast.dump(ast.parse(p.read_bytes())).encode()).hexdigest()
                          for p in _review_sources()})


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
        if case.get("kind") == "Reversal":
            case["kind"] = "Loss"  # a positive minute mark alone is insufficient
        key = case.pop("identity", None)
        if not key:
            continue
        t = by_id.get(key)
        if not t or t.get("net") is None or round(t["net"], 2) != case["impact_rs"]:
            case["detail"] += " Matching observer evidence unavailable."
            continue
        stages = [t.get(k) or "unavailable" for k in ("before", "fill", "sale")]
        odds = f"{t['probability']:.1f}%" if t.get("probability") is not None else "unavailable"
        case["detail"] += (f" Entry evidence before trigger · {stages[0]}. First held reading · {stages[1]}. At exit · {stages[2]}."
                           f" The book's past win rate · {odds}.")
        high = t.get("full_bid_peak")
        if high is None:
            case["detail"] += " No verified full-size bid samples."
        else:
            case["detail"] += (f" Highest observed net at full-size bids · {_money(high)} at {t['peak_at']} "
                               f"({t['bid_samples']} samples). A sample is not a guaranteed fill.")
            # A few seconds a few rupees above cost is noise. A reversal is a real profit given back.
            if t["net"] < 0 and case.get("paid_rs"):
                # A single best bid cannot establish persistence.
                sustained = t.get("five_pct_run", 0) >= 3 and t.get("five_pct_span_s", 0) >= 2
                case["kind"] = "Reversal" if sustained and high >= .05 * case["paid_rs"] else "Loss"
                if high > 0:
                    case["detail"] += (f" Peak {100*high/case['paid_rs']:.2f}% of premium paid. "
                                       f"Longest run at +5% net or higher · {t.get('five_pct_run',0)} distinct depth marks. "
                                       f"Longest verified span with three or more · {t.get('five_pct_span_s',0):g}s. "
                                       "Review flag requires ≥2s with gaps ≤3s. Missing marks break a run. "
                                       "Unobserved persistence remains unknown.")
            elif t["net"] > 0 and high > t["net"]:
                case["detail"] += (f" Observed peak minus sale · ₹{high-t['net']:,.2f}. "
                                   "Capturing that peak would require knowing its timing and obtaining the price.")
            if t.get("longest_gap_s") is not None:
                case["detail"] += f" Longest gap between verified bids, including the endpoints · {t['longest_gap_s']:.1f}s."


LEAK_KEYS = ("entry_rs", "exit_rs", "charges_rs", "losers_rs", "giveback_rs", "idle_min", "far_buys")
LEAK_SHORT = {"entry_rs": "Buy price", "exit_rs": "Sale price", "charges_rs": "Charges", "giveback_rs": "Given back"}
HEALTH = {"slow_pct": "Slow engine cycles (%)", "worst_ms": "Slowest engine cycle (ms)",
          "gaps": "Gaps between saved updates", "age_rejected": "Readings refused as too old",
          "observers": "Reading service restarts", "blackout_min": "Engine guard interruptions (minutes)",
          "looks_s": "Recorded engine cycles per scheduled second"}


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
        leaks["idle_min"] = funnel.get("eligible_quiet_minutes", funnel["quiet_minutes"])
    return leaks


def _health_day(evidence):
    trade = evidence.get("detail") or {}
    perf, obs, funnel = trade.get("performance") or {}, trade.get("observer") or {}, trade.get("funnel") or {}
    counters = obs.get("counter_max") or {}
    return dict(slow_pct=round(100.0 * perf["over300"] / perf["cycles"], 2) if perf.get("cycles") else None,
                worst_ms=perf.get("worst_ms"), gaps=counters.get("gaps"), age_rejected=counters.get("ageRejected"),
                observers=max(0, obs["workers"] - 1) if obs.get("workers") else None,
                looks_s=perf.get("looks_s"),
                blackout_min=round(trade["guard"]["observed_s"]/60,3) if (trade.get("guard") or {}).get("complete") else None)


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
    """Diagnostic limits only. Each dimension excludes its own previous incident days."""
    steps = dict(slow_pct=.25, worst_ms=300, gaps=50, age_rejected=10, observers=1, blackout_min=.5, looks_s=.5)
    severe = dict(slow_pct=2, worst_ms=2000, gaps=1000, age_rejected=100, observers=5, blackout_min=4)
    today, notes, rows, early = recent[-1].get("health") or {}, [], [], []
    for key, label in HEALTH.items():
        now = today.get(key)
        if now is None:
            continue
        before = [d["health"][key] for d in recent[:-1] if (d.get("health") or {}).get(key) is not None
                  and key not in d.get("health_alerts", ())]
        usual = median(before) if len(before) >= 3 else None
        ref = median(before) if before else None
        bad = (now < 9 or (ref is not None and now < ref-steps[key])) if key=="looks_s" else (
            now >= severe[key] or (ref is not None and now >= max(1.5*ref, ref+steps[key])))
        rows.append(dict(label=label, dimension=key, alert=bad, value=f"{now:,.2f}".rstrip("0").rstrip("."),
                         note=(f"Usual over the last {len(before)} reviewed days · {usual:,.2f}".rstrip("0").rstrip(".")
                               if usual is not None else f"Earlier median {median(before):,.2f} over {len(before)} day(s). Provisional comparison."
                               if before else "No earlier measurements yet.")))
        if usual is not None and bad:
            notes.append(f"{label} · {now:,.1f} today against a usual {usual:,.1f}. Check the machine before the next session.")
        if usual is None and bad:
            early.append(f"{label.lower()} " + (f"{ref:g} → " if ref is not None else "") + f"{now:g}")
    if early:
        notes.append("Early warning · " + " · ".join(early) + ". Fewer than three prior measurements. Check data capture and timing.")
    return rows, notes


def _petitions(r, recent, watches=None, measured=None):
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
                          "Two comparable rounds and an execution review are needed before considering a change.")]
    queue += ideas.queue(total, days)
    for idea in queue:
        if idea.get("id") in (measured or {}):
            idea["status"] = measured[idea["id"]]
    for f in ideas.followups(watches if watches is not None else [(d["day"], d.get("leaks") or {}) for d in recent]):
        queue.append(dict(name="Did it work · " + f["idea"], status=f"{f['figure']} · {f['before']:,.0f} → {f['after']:,.0f} a session",
                          why=f"In use since {f['since']}", id=f["id"],
                          measure=f"{f['days_before']} sessions before, first {f['days_after']} since. Other things changed too."))
    done = ideas.closed()
    queue.append(dict(name=f"Already tested and closed · {len(done)}", status="Not tested again",
                      why=" · ".join(x["name"] for x in done[:40]),
                      measure="Each has its result and document in the ideas ledger (apex/conductor/ideas.py)."))
    return queue


def _idle_summary(recent, r):
    """Exploratory one-sided paired-day sign test. Ignore ties in the denominator."""
    from math import comb
    matched = set(r.get("eligible_dates", ()))
    for row in r.get("rows", []):
        matched.intersection_update(d["day"] for d in row.get("daily", []))
    values = [d["idle_pct"] for d in recent if d["day"] in matched and d.get("idle_pct") is not None]
    wins, losses = sum(v > 0 for v in values), sum(v < 0 for v in values)
    n = wins + losses
    result = "Insufficient non-tied days for a sign test."
    if n >= r.get("clean_days_needed", 15):
        p = sum(comb(n, k) for k in range(wins, n+1)) / 2**n
        result = f"One-sided sign test {p:.2%} assuming independent, equally likely signs."
    return [dict(label="While live was flat · observed signals only",
                 value=f"{wins} positive · {losses} negative · {len(values)-n} flat · {r['done']-len(values)} unavailable",
                 note="Only trades entirely inside idle periods. Median distinct returns on starting cash per trigger, "
                      "then mean over triggers each day. No participation means unavailable. " + result + " Exploratory only.")]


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
        mean = _money(_sum(g, "net_rs") / n if n else None)
        rows.append(dict(label=f"{name} · {regime.lower()}", value=f"{_money(_sum(g, 'net_rs'))} · {won}/{n} wins",
                         note=f"Observed net per trade · {mean}. Sessions · {len(g)}. Net runners · {runners}. Depth on both sides · {_sum(g, 'full_depth_trades')}. "
                              f"Never above cost on recorded prints over at least one minute · {stalled}."))
    return rows


def _learning(recent, today):
    """Descriptive performance only. A calibration reference sees strictly earlier sessions."""
    rows, previous = [], {}
    measures, calibration, rates = [], [], {}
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
                if p is not None:
                    rates.setdefault(book, set()).add(p)
            elif p is not None and book in previous:
                rates.setdefault(book, set()).add(p)
                # Laplace smoothing. Today's wins never update their own reference.
                hist = previous[book]
                baseline = (1 + sum(hist)) / (2 + len(hist))
                hit = int(net > 0)
                calibration.append(((p / 100 - hit) ** 2, (baseline - hit) ** 2))
    if calibration and any(len(ps) > 1 for ps in rates.values()):
        model, base = map(fmean, zip(*calibration))
        measures.append(dict(label="Book's past win rate vs its own earlier days", value=f"{model:.3f} vs {base:.3f}",
                             note=f"Error on {len(calibration)} closes today; a coin toss scores 0.250, lower is better. "
                                  "Earlier closes only set the reference. These rates describe book history."))
    elif calibration:
        measures.append(dict(label="Book's past win rate", value="No variation within books",
                             note="Error comparison withheld. A coin toss scores 0.250."))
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
            if isinstance(row.get("delta_rs"), (float, int)) and row.get("status") not in ("Excluded", "No effect"):
                series.setdefault((row["name"], row.get("rule"), d.get("mark")), []).append(row["delta_rs"])
    result = []
    for row in recent[-1].get("shadow", []):
        diff = series.get((row["name"], row.get("rule"), recent[-1].get("mark")), [])
        note = row.get("note", "")
        if diff:
            note += (f" · Last {len(recent)} reviews, {len(diff)} with a different trade · {sum(v>0 for v in diff)} ahead, "
                     f"{sum(v<0 for v in diff)} behind · {_money(sum(diff))} total difference."
                     + (" Too few days to read." if len(diff) < 8 else ""))
        if len(diff) >= 6 and row.get("rule") and recent[-1].get("mark"):
            before, now = fmean(diff[-6:-3]), fmean(diff[-3:])
            note += (f" Mean difference, last two groups of three changed days · {_money(before)} → {_money(now)}."
                     + (" Recent results deteriorated. Check the changed trades." if now < before and now < 0 else ""))
        result.append(dict(row, note=note))
    return result


def _history(base, day):
    archive = []
    # An interrupted comparison has no normal closing verdict. Keep the
    # original dated summaries in place and show the interruption even
    # when the owner starts on a different laptop with no local journals.
    cutoff = cycle.rounds.ROUNDS[0].get("interrupted_after")
    if cutoff and day > cutoff:
        prior, dates = cycle.window(cutoff)
        if 0 < len(dates) < prior["sessions"]:
            saved = sum(bool(_summary(base, d)) for d in dates)
            archive.append({"name": prior["name"], "from": prior["from"], "to": dates[-1],
                            "decision": f"Interrupted · {len(dates)}/{prior['sessions']} dates · "
                                        f"{saved} local seals · Doc 252 coverage and version faults · no verdict"})
    for path in sorted((base / "closed").glob("????-??-??.json"))[-24:]:
        if path.stem >= day or cutoff and path.stem <= cutoff:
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


def _decision_rows(report):
    """Exclude presentation-only fields. Recompute the complete criteria from sealed inputs."""
    keys = ("account", "days", "passed", "tests", "ahead_rs", "guard_notes", "better", "worse",
            "worst_day_rs", "worst_tolerance_rs", "depth_ahead_rs", "execution_unverified",
            "stressed_ahead_rs", "depth_different", "touch_notional_rs", "daily")
    return [{k: row.get(k) for k in keys} for row in report.get("rows", ()) if isinstance(row,dict)]


def _previous_passed(base, spec, policy_id=None, review_id=None):
    """Recompute the last window from its checked day records. Never trust an archived candidate list alone."""
    if spec["from"] <= cycle.rounds.ROUNDS[0]["from"] or spec.get("fresh_after"):
        return []
    prior, dates = cycle.window((date.fromisoformat(spec["from"]) - timedelta(days=1)).isoformat())
    earlier = cycle.read(base / "closed" / (dates[-1] + ".json")) if dates else {}
    if not dates or len(dates) != prior["sessions"] or earlier.get("over") is not True:
        return []
    checked = cycle.assess(prior, dates, {d: _summary(base, d) for d in dates})
    if (earlier.get("last_day") != dates[-1] or earlier.get("from") != prior["from"]
            or earlier.get("passed") != checked["passed"] or earlier.get("policy_id") != checked.get("policy_id")
            or earlier.get("review_policy_id") != checked.get("review_policy_id")
            or (review_id and checked.get("review_policy_id") != review_id)
            or _decision_rows(earlier) != _decision_rows(checked)):
        return []
    if policy_id is None:
        return checked["passed"]
    if checked.get("policy_id") != policy_id or checked.get("rebaselined"):
        return []
    return [x["account"] for x in checked["rows"] if x["passed"] and not x.get("guard_notes")]


def _confirm(base, spec, result):
    result["confirmed"] = []
    if result.get("passed") and result.get("policy_id") and not result.get("rebaselined"):
        prior = _previous_passed(base, spec, result["policy_id"], result.get("review_policy_id"))
        result["confirmed"] = [x["account"] for x in result["rows"]
                               if x["passed"] and not x.get("guard_notes") and x["account"] in prior]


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
        accounts = evolution_accounts.analyze(data, day, participants=[spec["live"], *spec["challengers"]],
                                             calibration_paths=True)
    except Exception as exc:
        accounts = dict(accounts={}, issues=[f"Account reconciliation unavailable ({type(exc).__name__})"])
    try:
        evidence = evolution_evidence.analyze(data, day)
    except Exception as exc:
        evidence = dict(issues=[f"Signal evidence unavailable ({type(exc).__name__})"])
    try:
        from . import evolution_observations
        observations = evolution_observations.analyze(data, day)
        evidence.setdefault("metrics", []).extend(observations["metrics"])
        evidence.setdefault("issues", []).extend(observations["issues"])
        evidence.setdefault("detail", {})["observations"] = observations["detail"]
    except Exception as exc:
        evidence.setdefault("issues", []).append(f"Later bid comparisons unavailable ({type(exc).__name__})")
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
                    leaks=_leak_day(accounts, evidence), health=_health_day(evidence),
                    idle_pct=accounts.get("details", {}).get("idle_pct") if not conflicts else None)
    if late:
        snapshot["late"] = True
    paths = accounts.pop("_calibration_paths", {})
    if day >= "2027-01-04":
        accounts["_lead253"] = paths.get(LIVE, [])
    if trade.get("opportunity_study"):
        snapshot["opportunity234"] = trade["opportunity_study"]
    try:
        from . import calibration234
        snapshot["calibration234"] = calibration234.compact(data, snapshot, paths)
    except Exception as exc:
        evidence.setdefault("issues", []).append(f"Regime evidence unavailable ({type(exc).__name__}).")
    if trade.get("premium_lab"):
        try:
            from . import premium_review
            snapshot["premium_forward"] = premium_review.compact(trade["premium_lab"])
        except (KeyError, TypeError, ValueError, AttributeError):
            evidence.setdefault("issues", []).append("Premium comparison summary unavailable.")
    if trade.get("observations"):
        try:
            snapshot["observations"] = evolution_observations.compact(trade["observations"])
        except (KeyError, TypeError, ValueError):
            evidence.setdefault("issues", []).append("Score comparison summary unavailable.")
    reason = cycle.rebaselines(data).get(day)
    if reason and dates:
        snapshot["rebaseline"] = reason
    return snapshot, accounts, evidence


def _project(base, card, r, recent, accounts, evidence, watches=None):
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
        issues.insert(0, f"{r['dropped_days']} session(s) excluded by the record or version checks · "
                         f"{r['eligible_days']} counted, {r['clean_days_needed']} needed by the end.")
    if r.get("rules_changed"):
        issues.insert(0, f"Trading version changed on {', '.join(r['rules_changed'])}. "
                         "These dates cannot count against the original version. No automatic reset.")
    if not r["over"]:
        remaining = r["sessions"] - r["done"]
        needed = r["clean_days_needed"]
        short = [row["name"] for row in r["rows"] if row["days"] + remaining < needed]
        if r["eligible_days"] + remaining < needed:
            issues.insert(0, "Too few sessions remain to qualify. Keep recording through the scheduled end.")
        elif short:
            issues.insert(0, "Too few remaining sessions to reach matched coverage for " + ", ".join(short) + ".")
    for moved in r.get("rebaselined", []):
        issues.append("Trading rules changed on purpose · " + moved)
    trade = evidence.get("detail", {})
    highlights = evidence.get("highlights", []) + list(reversed(accounts.get("highlights", [])))
    if r["over"]:
        named = ", ".join(map(book_names.short, r["passed"]))
        confirmed = ", ".join(map(book_names.short, r.get("confirmed", [])))
        highlights.insert(0, "Round closed. " + (
            f"Two matching rounds · {confirmed}. Verify prices and evidence before any decision." if confirmed else
            f"Six tests passed · {named}. Review objections and verify again on fresh dates." if named else
            "No challenger passed. The live account stays.") + " The next round starts on the next session.")
    elif r["sessions"] - r["done"] <= cycle.rounds.WARN_LAST and not r["next_registered"]:
        highlights.insert(0, "No new comparison registered. Unless one is prepared before the boundary, the same policies will run again on fresh dates.")
    if r["continuation"]:
        highlights.insert(0, "Fresh confirmation window using the same registered alternatives. No strategy was promoted.")
    if r.get("fresh_after"):
        highlights.insert(0, f"New comparison from {r['from']}. Round 1 ended incomplete after {r['fresh_after']}. "
                          "No earlier results carried over. Two complete matching comparisons are required.")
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
            highlights.insert(1, f"While the account was flat, other accounts traded {flat['distinct']} distinct signals · "
                                 f"{flat['positive']} up, {flat['negative']} down.{middle} One signal copied by many accounts counts once.")
        obs = trade.get("observer", {})
        if obs.get("sampled_drawdown_rs") is not None:
            highlights.insert(2, f"Largest observed fall including open positions · at least ₹{obs['sampled_drawdown_rs']:,.2f}. "
                                 "The booked figure uses closed trades only.")
        leak, n_days = _leaks(recent)
        if leak:
            order = sorted(((k, v) for k, v in leak.items() if k.endswith("_rs") and k != "losers_rs"), key=lambda kv: -kv[1])
            metrics.insert(1, dict(label=f"Costs and missed peaks · {n_days} reviewed session{'s' if n_days != 1 else ''}",
                                   value=" · ".join(f"{LEAK_SHORT[k]} {_money(-v)}" for k, v in order[:3]),
                                   note=" · ".join(f"{ideas.LEAKS[k]} {_money(-v) if k.endswith('_rs') else format(v, ',.0f')}"
                                                   for k, v in leak.items() if k != "losers_rs") + ". In-spread comparisons only. Figures overlap. Observed peaks are hypothetical."))
    if not a.get("valid"):
        metrics = [m for m in metrics if m["label"] not in ("Book's past win rate at entry", "Sampled intraday drawdown")]
    if a.get("valid"):
        refusals = accounts.get("details", {}).get("refusals", [])
        for group in sorted(refusals, key=lambda x: -x["total"])[:12]:
            kind = "Already holding" if group.get("kind") == "occupied" else "Rule refusal"
            src = group.get("source_gross") or {}
            metrics.append(dict(label=f"{kind} · {book_names.short(group['account'])} · {group['reason']}", round_sensitive=True,
                                value=f"{group['total']} events · peers {group['won']} positive · {group['lost']} negative",
                                note=(f"Source before charges · {src['won']} positive, {src['lost']} negative, {src['flat']} flat, {src['unknown']} unknown. " if src else "") +
                                     f"Peers · {group['mixed']} mixed or flat, {group['unknown']} unmatched. Other accounts with the same "
                                     "source, contract and trigger only. Their exits and capital can differ."))
    measured = {}
    if trade.get("observations", {}).get("horizons"):
        measured["W-scores"] = "Measuring later bids · coverage and overlap in Evidence"
    if "sr_comparison" in trade:
        sr = trade["sr_comparison"]
        delta = sr.get("booked_delta_rs")
        measured["W-sr"] = ("Paired results withheld · see Evidence" if delta is None else
                            f"Weighted minus raw · {_money(delta)} after charges" +
                            ("" if sr.get("eligible") else " · provisional"))
    elif trade.get("sr"):
        measured["W-sr"] = f"{trade['sr']['closes']} closes today · " + ("settled" if trade["sr"]["settled"] else "unsettled")
    if accounts.get("details", {}).get("refusals") and a.get("valid"):
        measured["W-gates"] = "Measuring recorded refusals and occupied accounts"
    if recent[-1].get("idle_pct") is not None:
        measured["W-idle"] = "Measuring holds fully inside idle periods · read results at round close"
    if r.get("over"):
        metrics.extend(dict(m,round_sensitive=True) for m in _idle_summary(recent, r))
    observations = trade.get("observations") or {}
    if observations.get("sr"):
        metrics.append(dict(label="S/R · high and low source",
                            value="Observer · every accepted publication" if observations.get("observer_sr") else "Saved journal sample",
                            note="Missing spot and futures stay blank. Follow-ups require an exact matching journal reading."))
    research = _petitions(r, recent, watches, measured)
    if r.get("history"):
        prev = r["history"][-1]
        research.insert(1,dict(name="Previous round · "+prev["name"], status=prev["decision"],
                               why=f"Scheduled sessions {prev['from']} to {prev['to']}.",
                               measure="Check the closed record before repeating a proposal. Each new round is separate."))
    research += ideas.diagnostics(recent)
    return dict(schema=1, day=day, generated=datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST"),
                live=recent[-1]["live"], round=r, highlights=highlights, issues=list(dict.fromkeys(issues)),
                metrics=metrics + health_rows + _learning(recent, recent[-1]) + _sources(recent),
                scores=evidence.get("scores", []) if a.get("valid") else [],
                urgent=health_notes, sr=observations.get("observer_sr") or observations.get("sr", {}),
                sr_source="Observer publications" if observations.get("observer_sr") else "Saved journal sample",
                cases=accounts.get("cases", []), shadow=_shadow_history(recent), next=research,
                weekly=_weekly(recent), trend=[d["live"] for d in recent])


def _dashboard(view):
    """Withhold interim comparison results even from the public JSON. Keep the full audit locally."""
    r = view["round"]
    if r["over"]:
        return view
    if automation := view.get("automation"):
        participants = {row.get("account") for row in r.get("rows", [])}
        variants = [dict(book=item["book"],status="Sealed", reason="Part of the ongoing comparison.")
                    if item.get("book") in participants else {k:v for k,v in item.items() if k!="profile"}
                    for item in automation.get("variants", [])]
        view = dict(view, automation=dict(automation, variants=variants))
    public = {k: r[k] for k in ("name", "from", "done", "sessions", "over", "history", "issues",
                               "scheduled_days", "eligible_dates", "eligible_days", "clean_days_needed",
                               "dropped_days", "incomplete", "next_registered", "review_pending",
                               "fresh_after", "rules_changed") if k in r}
    public.update(passed=[], confirmed=[], rows=[
        {k: row[k] for k in ("account", "name", "days", "missing_days", "issues") if k in row}
        for row in r["rows"]])
    if not r.get("done"):
        return dict(view, round=public)
    # Even the statuses, clones, selected winning cases and discussion of peers can give away
    # a direction. Keep them in the dated local audit, outside the public progress response.
    cases = [{k:v for k,v in x.items() if k != "peer_detail"} for x in view.get("cases", [])
             if not x.get("peer_sensitive") and x.get("kind") in ("Runner","Win","Loss","Reversal","Flat")]
    metrics = [x for x in view.get("metrics", []) if not x.get("round_sensitive")]
    participants = {x.get("account") for x in r["rows"]}
    shadow = []
    for x in view.get("shadow", []):
        # Across the whole table remove absolute nets, history, identities of clones
        # and peer outcomes. A nonparticipant can still show its own rule's delta.
        if x["name"] in participants:
            shadow.append(dict(name=x["name"], status="Sealed", note="Participating in the active round."))
        else:
            shadow.append(dict(name=x["name"], status=x.get("status"), delta_rs=x.get("delta_rs"),
                               note="Rule difference only. Account totals and matching trades are sealed."))
    return dict(view, round=public, cases=cases, shadow=shadow, metrics=metrics,
                weekly=view.get("weekly", [])[:2],
                highlights=[x for x in view.get("highlights", []) if not x.startswith(
                    ("Shadow 24", "While the account was flat", "Other-account"))])


def publish(data, card, *, late=False, defer_close=False):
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
    late = late or day < newest
    if late and ((base / "days" / (day + ".json")).exists() or not dates):
        raise ValueError("Refusing to replace sealed history with a backdated review")
    daily_path = base / "days" / (day + ".json")
    review_path = base / "reviews" / (day + ".json")
    if review_path.is_file() and not daily_path.exists():
        # Restore exactly the sealed record, never recalculate away an earlier flag.
        old = cycle.read(review_path)
        seal = old.get("sealed_session") or {}
        if (not isinstance(seal,dict) or seal.get("day") != day or seal.get("schema") != 1
                or seal.get("digest") != cycle._digest({k:v for k,v in seal.items() if k != "digest"})
                or not isinstance(old.get("round"),dict) or not isinstance(old.get("dashboard"),dict)
                or old["dashboard"].get("day") != day or old.get("review_version") != seal.get("review_version")):
            raise ValueError("Damaged session record requires independent review")
        cycle.write(daily_path, seal)
        return old["round"], old["dashboard"]
    previous = _summary(base, day)
    witness = _review_witness()
    version = _review_version()
    if daily_path.exists() and not previous:
        raise ValueError("Damaged session record requires independent review")
    if previous and previous.get("review_version") != version:
        raise ValueError("Sealed review uses a different version. Recalculate in a separate directory.")
    snapshot, accounts, evidence = _daily(data, card, spec, dates, late=late)
    snapshot = dict(snapshot, review_version=version, review_policy_id=cycle.review_policy_id())
    if dates:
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
        if not defer_close:
            _finish_missed_windows(base, spec)
        _confirm(base, spec, r)
    prior = [p.stem for p in (base / "days").glob("????-??-??.json") if p.stem < day]
    history = [record for d in sorted(prior)[-99:] if (record := _summary(base, d))]
    history.append(snapshot)
    automation = None
    if day >= "2027-01-04":
        # Reuse the already reconciled account path without reading market
        # files or storing the private path in the public dashboard.
        lead = accounts.pop("_lead253", [])
        try:
            from . import evolution_studies
            evolution_studies.close_studies(data, snapshot, lead,
                                            history[-2] if len(history)>1 else {}, evidence)
        except Exception as exc:
            evidence.setdefault("issues", []).append(f"Entry and exit review unavailable ({type(exc).__name__}).")
        if old := previous.get("study253"):
            # Re-running the close must not reinstate a skipped session,
            # remove an enrolled signal or replace an unpriced outcome.
            study = snapshot.get("study253", {})
            if any(old.get(k) != study.get(k) for k in
                   ("excluded", "excludedDays", "proof", "first30", "interrupted", "method", "mark", "cash")):
                raise ValueError("Cannot change a sealed entry study by rerunning the review.")
        try:
            from . import evolution_learning
            automation = evolution_learning.close(data, snapshot, lead, history)
        except Exception as exc:
            reason = f"Evolution journal or review failed verification ({type(exc).__name__})."
            evidence.setdefault("issues", []).append(reason)
            automation = dict(day=day, status="Evidence withheld", blockers=[reason],
                              next="Inspect the dated journal. No account change is authorized.")
        if (previous.get("automation254") or {}).get("clean") is False and (
                snapshot.get("automation254") or {}).get("clean"):
            raise ValueError("A previously excluded Evolution day cannot be made clean by rerunning it.")
    if snapshot.get("opportunity234"):
        try:
            from . import opportunity234
            evidence.setdefault("metrics", []).extend(opportunity234.history(history))
        except (KeyError, TypeError, ValueError, AttributeError):
            evidence.setdefault("issues", []).append("Cross-day opportunity comparison unavailable.")
    try:
        from . import calibration234
        profile = calibration234.review(history)
        evidence.setdefault("metrics", []).extend(calibration234.present(profile))
        evidence.setdefault("detail", {})["calibration234"] = profile
    except Exception as exc:
        evidence.setdefault("issues", []).append(f"Prior-session comparison unavailable ({type(exc).__name__}).")
    if snapshot.get("premium_forward") and day >= "2026-12-30":
        try:
            from . import premium_review
            evidence.setdefault("metrics", []).extend(premium_review.history(history))
        except (KeyError, TypeError, ValueError, AttributeError):
            evidence.setdefault("issues", []).append("Cross-day premium comparison unavailable.")
    snapshot["health_alerts"] = [x["dimension"] for x in _health(history[-20:])[0] if x["alert"]]
    if snapshot.get("observations"):
        try:
            from . import evolution_observations
            evidence.setdefault("metrics", []).extend(evolution_observations.history(history))
        except (KeyError, TypeError, ValueError):
            evidence.setdefault("issues", []).append("Cross-day score comparison unavailable.")
    watches = None
    if any(x.get("watch") for x in ideas.by_status("adopted")):
        # An adopted change's comparison dates must not slide out of the trailing chart.
        watches = [(d["day"], d.get("leaks") or {}) for d in
                   [*(_summary(base, key) for key in sorted(prior)[:-99]), *history] if d.get("live", {}).get("valid")]
    view = _project(base, card, r, history[-20:], accounts, evidence, watches)
    if automation:
        view["automation"] = automation
    if study := snapshot.get("study253"):
        view["studyGate"] = {k:study[k] for k in ("policy", "proof", "cash", "method")}
        view["studyGate"]["enrolled"] = len(study["first30"])
    if automation and len(json.dumps(view, ensure_ascii=False, allow_nan=False).encode()) + 96 > MAX_VIEW:
        # Keep the existing review available even on unusually large days.
        overview = automation.get("accounts",{})
        view["automation"] = dict(day=day, status="Full report in dated review",
                                  accounts={k:overview[k] for k in ("day","status","days","required","clean",
                                          "released","canPass","counted","comparable") if k in overview},
                                  next="The detailed Evolution tables exceeded the dashboard size limit.")
    if len(json.dumps(view, ensure_ascii=False, allow_nan=False).encode()) + (96 if automation else 2) > MAX_VIEW:
        raise ValueError("Progress projection too large")
    if _review_witness() != witness:
        raise ValueError("Review sources changed during calculation. Retry after edits finish.")
    seal = dict(snapshot, digest=cycle._digest(snapshot))
    cycle.write(daily_path, seal)
    cycle.write(review_path, dict(dashboard=view, details=accounts.get("details", {}),
                evidence=evidence.get("detail", {}), round=r, review_version=version, sealed_session=seal))
    if r["over"] and not defer_close:
        cycle.write(base / "closed" / (day + ".json"), r)
    if defer_close and day >= newest and not late:
        pending = dict(view, round=dict(r, over=False, review_pending=True),
                       issues=["Recovering prior sessions. The comparison remains provisional.", *view["issues"]],
                       highlights=["Today’s ledger is available. Earlier sessions are being checked."])
        pending.pop("automation",None)
        cycle.write(latest, _dashboard(pending))
    elif day >= newest and not late:
        public = _dashboard(view)
        if (plan := snapshot.get("automation254",{}).get("plan")) is not None:
            projection = base / "plans" / (day+".json")
            cycle.write(projection, dict(day=day,automation254=dict(plan=plan)))
            public = dict(public, planDigest=hashlib.sha256(projection.read_bytes()).hexdigest())
        cycle.write(latest, public)
    return r, view


def missed_days(data, day):
    """Sessions of DAY's round before DAY that have no review record yet, oldest first."""
    base = cycle.folder(data)
    spec, dates = cycle.window(day)
    candidates = dates[:-1]
    if dates and spec["from"] > cycle.rounds.ROUNDS[0]["from"]:
        _, prior = cycle.window((date.fromisoformat(spec["from"]) - timedelta(days=1)).isoformat())
        if prior and not (base / "closed" / (prior[-1] + ".json")).exists():
            candidates = prior + candidates
    return [d for d in candidates if not (base / "days" / (d + ".json")).exists()
            and ((base / "reviews" / (d + ".json")).is_file() or
                 ((base / "open" / (d + ".json")).is_file() and
                  (Path(data) / "paper" / (d + ".json")).is_file() and
                  (Path(data) / "paper" / f"{LIVE}_{d}.jsonl").is_file()))]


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
    _confirm(base, spec, verified)
    return verified if cycle._digest(verified) == cycle._digest(dict(result, next=verified["next"],
                                                                    next_registered=verified["next_registered"])) else None
