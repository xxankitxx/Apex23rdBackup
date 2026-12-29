"""After-close trigger regimes and strictly earlier-day calibration for the live pair.

Only reconciled, fully swept closes with signal-time regime enter the study.
Probability targets are net wins on the *same* trade. Scores, target races and
probabilities partway through the hold are different questions. No live imports,
trading decisions, fitting on the evaluation day or automatic model changes.
"""
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from math import isfinite
from pathlib import Path
from statistics import fmean

from .rounds import ROUNDS


LIVE = ROUNDS[0]["live"]
PAIR = ("apex_edge", "spot_orb45")
STATES = ("EXHAUSTION", "BREAKOUT", "DIRECTIONAL", "COMPRESSION", "RANGE", "UNCERTAIN")
MODEL = Path(__file__).parents[1] / "engine" / "summit_odds_pair.json"
# Experimental prior mass. Fixed before the first scored day. The display
# minimum mirrors the pair model's held band safeguards (summit_odds.py).
MASS, MIN_TRADES, MIN_DAYS = 10, 25, 15
SCHEMA = 1
WINDOW = 20
TRAINING_DAYS = 100


def _number(v):
    return type(v) in (int, float) and isfinite(v)


def _rates(day):
    try:
        body = MODEL.read_bytes().replace(b"\r\n", b"\n")
        d = json.loads(body)
        if (d["version"] != 1 or date.fromisoformat(d["last"]) >= date.fromisoformat(day)
                or date.fromisoformat(d["first"]) > date.fromisoformat(d["last"])):
            return None, {}
        rates = {}
        for name in PAIR:
            b = d["books"][name]
            if (type(b["n"]) is not int or type(b["won"]) is not int
                    or not 0 <= b["won"] <= b["n"] or b["n"] == 0):
                return None, {}
            rates[name] = round(100 * b["won"] / b["n"], 1)
        return hashlib.sha256(body).hexdigest(), rates
    except (OSError, KeyError, ValueError, TypeError):
        return None, {}


def _fill_rate(t, observed, rates):
    ev = observed.get((t["src"], t["key"], t["t_in"]))
    # evolution_evidence validates that the actual fill-stage reading belongs
    # to this purchase, was captured within 2 seconds and arrived before exit.
    if not ev or not ev.get("fill") or ev.get("fill_basis") != "sweep/sweep":
        return None
    p = ev.get("probability")
    if (ev.get("net") != t["net_rs"] or ev.get("exit") != t["t_out"]
            or ev.get("units") != t["qty"] or not _number(p)
            or p != rates.get(t["src"])):
        return None
    return p


def compact(data, snapshot, paths):
    """Compress already reconciled paths passed by evolution_accounts, in memory.

    The data argument is kept for consistency with the nightly report interface.
    No tape, daily paper JSON or launch state is read a second time.
    """
    day = snapshot["day"]
    model, rates = _rates(day)
    hits = {}
    for obs in snapshot.get("trade_evidence", []):
        key = (obs.get("book"), obs.get("contract"), obs.get("filled_at"))
        hits[key] = None if key in hits else obs
    out = dict(schema=SCHEMA, model=model, rates=rates, books={})
    for name, ledger in snapshot["accounts"].items():
        rows = paths.get(name)
        book = out["books"][name] = dict(verified=False, rows=[], excluded={})
        if (ledger.get("valid") is not True or ledger.get("still_open") != 0
                or not isinstance(rows, list) or len(rows) != ledger["trades"]
                or round(sum(t["net_rs"] for t in rows), 2) != ledger["net_rs"]
                or name == LIVE and snapshot.get("live", {}).get("valid") is not True):
            continue
        book["verified"] = True
        exclude = Counter()
        for t in rows:
            # signal_trig is fixed at the trigger. The later fill can already
            # have a different regime, so t.regime must never substitute.
            state = (t.get("signal_trig") or {}).get("regime")
            if t.get("fill_in") != "sweep" or t.get("fill_out") != "sweep":
                exclude["estimated"] += 1
            elif (not _number(t.get("trigger_t")) or t["trigger_t"] != t.get("journal_trigger")
                  or not t["trigger_t"] <= t["t_in"] < t["t_out"]
                  or state not in STATES or not _number(t.get("net_rs"))
                  or t.get("unresolved") or t.get("unpriced")):
                exclude["unverified"] += 1
            else:
                row = dict(source=t["src"], regime=state, net=t["net_rs"])
                if name == LIVE:
                    row["rate"] = _fill_rate(t, hits, rates)
                book["rows"].append(row)
        book["excluded"] = dict(exclude)
    return out


def _regimes(groups):
    """Leave entire sessions out together. Bounds describe sensitivity, not a CI."""
    by_source = defaultdict(lambda: defaultdict(list))
    for (account, source, _), by_day in groups.items():
        for day, values in by_day.items():
            by_source[account, source][day].extend(values)
    table = []
    for (account, source, regime), by_day in sorted(groups.items()):
        daily = [sum(net) for net in by_day.values()]
        results = [q for values in by_day.values() for q in values]
        n = len(results)
        total = sum(daily)
        omitted = [round((total - x) / (n - len(values)), 2)
                   for x, values in zip(daily, by_day.values())] if len(daily) > 1 else []
        table.append(dict(account=account, source=source, regime=regime, trades=n,
                          days=len(daily), wins=sum(x > 0 for x in results),
                          losses=sum(x < 0 for x in results), losing_days=sum(x < 0 for x in daily),
                          net_rs=round(total, 2), mean_rs=round(total / n, 2), worst_day_rs=round(min(daily), 2),
                          omit_one_day_mean_rs=[min(omitted), max(omitted)] if omitted else None,
                          forward=_net_error(by_source[account, source], by_day)))
    return table


def _net_error(all_days, state_days):
    """Can the signal regime improve estimates of this book's net per close?

    Compare the unconditional earlier mean against one where prior closes in
    this regime get twice the weight of others. Require both kinds of history.
    One observed close enters each predictor just once. A date's error averages
    its closes first so that a busy date cannot stand in for multiple days.
    """
    total = own = count = same = 0
    errors = []
    for day, values in sorted(all_days.items()):
        sample = state_days.get(day, ())
        if sample and 0 < same < count:
            plain = total/count
            conditional = (own + .5*(total-own)) / (same + .5*(count-same))
            errors.append((fmean(abs(x-plain) for x in sample),
                           fmean(abs(x-conditional) for x in sample), len(sample)))
        total += sum(values)
        count += len(values)
        own += sum(sample)
        same += len(sample)
    if not errors:
        return None
    return dict(days=len(errors), trades=sum(n for _, _, n in errors),
                plain_mae_rs=round(fmean(x for x, _, _ in errors), 2),
                regime_mae_rs=round(fmean(y for _, y, _ in errors), 2),
                days_better=sum(y < x for x, y, _ in errors),
                days_worse=sum(y > x for x, y, _ in errors))


def _estimate(prior, source, state, p):
    """Each prior close enters once. Pool other regimes toward the shown rate.
    Then pool this regime toward that reference. A flat trade is a non-win.
    """
    other = [k for k in prior if k[0] == source and k[1] != state]
    n = sum(prior[k][0] for k in other)
    wins = sum(prior[k][1] for k in other)
    base = (MASS*p + wins)/(MASS + n)
    count, won = prior.get((source, state), (0, 0))
    return (MASS*base + won)/(MASS + count), count, n


def _reliability(scored, method):
    rows = []
    for band in range(0, 100, 10):
        items = [x for x in scored if min(9, int(x[method]*10)) == band//10]
        if items:
            rows.append(dict(lower_pct=band, trades=len(items), days=len({x["day"] for x in items}),
                             forecast_pct=round(100*fmean(x[method] for x in items), 2),
                             won_pct=round(100*fmean(x["won"] for x in items), 2)))
    return rows


def _error(scored):
    if not scored:
        return None
    by_day = defaultdict(list)
    for x in scored:
        by_day[x["day"]].append((x["adaptive"]-x["won"])**2 - (x["shown"]-x["won"])**2)
    paired = [fmean(values) for values in by_day.values()]
    return dict(trades=len(scored), days=len(paired),
                shown_brier=round(fmean((x["shown"]-x["won"])**2 for x in scored), 6),
                adaptive_brier=round(fmean((x["adaptive"]-x["won"])**2 for x in scored), 6),
                equal_day_delta=round(fmean(paired), 6), days_better=sum(x < 0 for x in paired),
                days_worse=sum(x > 0 for x in paired), days_tied=sum(x == 0 for x in paired),
                shown_bands=_reliability(scored, "shown"), adaptive_bands=_reliability(scored, "adaptive"))


def review(history):
    """Review the most recent sealed records and the current provisional record.

    Ledger validity and completeness determine membership, not direction or amount
    of return. Account N and account M are never pooled into a single strategy.
    """
    today = history[-1]
    # The pair can trade just once a day. Do not make MIN_TRADES
    # unreachable by requiring them all within the 20-day scorecard.
    records = history[-TRAINING_DAYS:]
    first_scored = records[-WINDOW:][0]["day"]
    latest = today.get("calibration234") or {}
    current = latest.get("model")
    states = defaultdict(lambda: defaultdict(list))
    prior, dates = {}, defaultdict(set)
    excluded, omitted, scored = Counter(), Counter(), []
    n_days = 0
    if any(a["day"] >= b["day"] for a, b in zip(records, records[1:])):
        raise ValueError("Review dates must be distinct and increasing")
    for d in records:
        recent = d["day"] >= first_scored
        chunk = d.get("calibration234") or {}
        if (not d.get("mark") or d["mark"] != today.get("mark") or d.get("issues") != []
                or chunk.get("schema") != SCHEMA or not d.get("review_policy_id")
                or d["review_policy_id"] != today.get("review_policy_id")):
            if recent:
                excluded["incompatible_days"] += 1
            continue
        day, update = d["day"], []
        for account, ledger in d["accounts"].items():
            book = chunk["books"].get(account) or {}
            counts = (excluded if account == LIVE else omitted) if recent else Counter()
            if (book.get("verified") is not True or ledger.get("valid") is not True
                    or ledger.get("still_open") != 0
                    or len(book["rows"]) + sum(book["excluded"].values()) != ledger["trades"]):
                counts["invalid_account_days"] += 1
                continue
            counts.update(book["excluded"])
            if ledger.get("coverage_issues") != []:
                counts["coverage_days"] += 1
                counts["coverage_closes"] += len(book["rows"])
                continue
            if recent and account == LIVE:
                n_days += 1
            for row in book["rows"]:
                src, state, net = row["source"], row["regime"], row["net"]
                if state not in STATES or not _number(net):
                    raise ValueError("Invalid regime record")
                if recent:
                    states[account, src, state][day].append(net)
                if account != LIVE:
                    continue
                p = row.get("rate")
                if not current or current != chunk.get("model"):
                    counts["model_mismatch"] += 1
                    continue
                if src not in PAIR or not _number(p) or p != latest["rates"].get(src) or not 0 <= p <= 100:
                    counts["missing_rate"] += 1
                    continue
                p /= 100
                hit = int(net > 0)
                estimate, n, other = _estimate(prior, src, state, p)
                if recent and n + other:
                    scored.append(dict(day=day, source=src, regime=state, prior_regime=n,
                                       prior_other=other, shown=p, adaptive=estimate, won=hit))
                else:
                    counts["cold_start"] += 1
                update.append(((src, state), hit))
        # Freeze all estimates for this day before learning ANY of its results.
        for key, won in update:
            n, w = prior.get(key, (0, 0))
            prior[key] = n + 1, w + won
            dates[key].add(day)
    next_day = []
    for (src, state), (n, wins) in sorted(prior.items()):
        days = len(dates[src, state])
        p = latest["rates"][src]
        candidate = _estimate(prior, src, state, p/100)[0]
        next_day.append(dict(source=src, regime=state, trades=n, wins=wins, days=days, shown_pct=p,
                             research_pct=round(100*candidate, 1) if n >= MIN_TRADES and days >= MIN_DAYS else None))
    return dict(schema=SCHEMA, day=today["day"], window=min(WINDOW,len(records)), training_window=len(records),
                clean_live_days=n_days,
                excluded=dict(excluded), peer_excluded=dict(omitted), regimes=_regimes(states),
                scores=_error(scored), by_source={s: _error([x for x in scored if x["source"] == s]) for s in PAIR},
                today_scores=[x for x in scored if x["day"] == today["day"]], next_day=next_day)


def present(report):
    """Keep peer results behind the existing round disclosure gate."""
    live = [x for x in report["regimes"] if x["account"] == LIVE]
    e = report["excluded"]
    rows = [dict(label="Regime at signal · live sources",
                 value=f"{len(live)} groups · {report['clean_live_days']}/{report['window']} dates covered",
                 note=f"Full depth on both legs. Excluded {e.get('coverage_days', 0)} dates with ledger gaps, "
                      f"{e.get('estimated', 0)} estimated closes and {e.get('unverified', 0)} unverified regimes or closes. "
                      "Conditional results across dates with trades. No allocation changes.")]
    for x in sorted(live, key=lambda v: (-v["days"], -v["trades"]))[:3]:
        span = x["omit_one_day_mean_rs"]
        sensitivity = (f"Mean after omitting one day at a time ₹{span[0]:+,.2f} to ₹{span[1]:+,.2f}."
                       if span else "Only one date. Repeatability unknown.")
        f = x["forward"]
        if f:
            sensitivity += (f" Earlier-day mean absolute error, source alone vs regime weighting, "
                            f"₹{f['plain_mae_rs']:,.2f} vs ₹{f['regime_mae_rs']:,.2f} on {f['days']} dates.")
        rows.append(dict(label=f"{x['source']} · {x['regime'].lower()} at signal",
                         value=f"₹{x['mean_rs']:+,.2f} per trade · {x['wins']}/{x['trades']} wins",
                         note=f"{x['days']} active dates, {x['losing_days']} losing. {sensitivity}"))
    scores = report["scores"]
    rows.append(dict(label="After-cost win probability · earlier days only",
                     value=(f"Brier {scores['shown_brier']:.3f} shown vs {scores['adaptive_brier']:.3f} adjusted"
                            if scores else "No comparable closes yet"),
                     note=((f"{scores['trades']} observations on {scores['days']} dates. Lower error is better. "
                            if scores else "") +
                           f"{e.get('cold_start', 0)} first-date observations held for training, "
                           f"{e.get('missing_rate', 0) + e.get('model_mismatch', 0)} missing or incompatible rates. "
                           "Measured against book history at fill. The displayed live odds are unchanged.")))
    ready = [x for x in report["next_day"] if x["research_pct"] is not None]
    if ready:
        rows.append(dict(label="Next-session study · after-cost wins",
                         value=f"{len(ready)} source and regime groups",
                         note=" · ".join(f"{x['source']} {x['regime'].lower()} {x['research_pct']:.1f}%"
                                         for x in ready)))
    else:
        rows.append(dict(label="Next-session study · after-cost wins", value="Collecting evidence",
                         note=f"Looking back up to {TRAINING_DAYS} records. Estimate withheld until {MIN_TRADES} matched trades over {MIN_DAYS} dates "
                              "for that source and regime. No live override."))
    peers = [x for x in report["regimes"] if x["account"] != LIVE]
    if peers:
        rows.append(dict(label="Other funded books · signal regimes", value=f"{len(peers)} separate groups",
                         note="Full per-account results and day sensitivity in the dated local review.",
                         round_sensitive=True))
    return rows
