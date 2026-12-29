"""Offline trigger-state and probability checks on generated after-close records."""
from copy import deepcopy
from datetime import date, timedelta
import json

import pytest

from apex.conductor import calibration234 as c, evolution_accounts as accounts, evolution
from tests.test_evolution_accounts_223 import evidence, jsonl, DAY


PULL, OPEN = c.PAIR


@pytest.fixture(autouse=True)
def table(tmp_path, monkeypatch):
    path = tmp_path / "pair.json"
    path.write_text(json.dumps(dict(version=1, first="2026-11-01", last="2026-12-20",
                                    books={PULL: dict(won=20, n=50), OPEN: dict(won=30, n=50)})))
    monkeypatch.setattr(c, "MODEL", path)
    return path


def build(day, amounts, source=PULL, state="RANGE", name=c.LIVE):
    rows, obs = [], []
    for i, amount in enumerate(amounts):
        trigger = (date.fromisoformat(day)-date(1970, 1, 1)).days*86400 + 17000 + 120*i
        key = "NIFTY|OPT|2026-12-29|25000|CE"
        t = dict(key=key, src=source, trigger_t=trigger, journal_trigger=trigger, net_rs=amount,
                 fill_in="sweep", fill_out="sweep", qty=975, t_in=trigger+1, t_out=trigger+80,
                 regime="DIRECTIONAL", signal_trig=dict(regime=state))
        rows.append(t)
        obs.append(dict(book=source, contract=key, filled_at=t["t_in"], exit=t["t_out"], net=amount,
                        probability=40 if source == PULL else 60, fill="Mixed", units=975, fill_basis="sweep/sweep"))
    ledger = dict(valid=True, still_open=0, trades=len(rows), net_rs=sum(amounts), coverage_issues=[])
    return dict(day=day, issues=[], mark="base", review_policy_id="checks", accounts={name: ledger},
                live=dict(valid=True), trade_evidence=obs), {name: rows}


def record(*args, **kwargs):
    snap, paths = build(*args, **kwargs)
    return seal(snap, paths)


def seal(snap, paths):
    snap["calibration234"] = c.compact(None, snap, paths)
    return snap


def test_private_handoff_real_reconciliation_and_control(tmp_path, monkeypatch):
    events, saved = evidence([(36001, 2130)])
    t = saved["trades"][0]
    t.update(src=PULL, signal_trig=dict(regime="EXHAUSTION"), regime="BREAKOUT",
             fill_in="sweep", trigger_t=t["t_in"]-.25)
    for ev in events:
        if ev["event"] == "entry":
            ev.update(book=PULL, trigger=t["trigger_t"])
        if ev["event"] == "exit":
            ev.update(book=PULL, fill_in="sweep")
    paper = tmp_path / "paper"
    paper.mkdir()
    jsonl(paper/f"conductor_{DAY}.jsonl", events)
    (paper/f"{DAY}.json").write_text(json.dumps({c.LIVE: saved}))
    assert "_calibration_paths" not in accounts.analyze(tmp_path, DAY)
    result = accounts.analyze(tmp_path, DAY, calibration_paths=True)
    paths = result.pop("_calibration_paths")
    assert result["accounts"][c.LIVE]["valid"]
    snap = dict(day=DAY, accounts=result["accounts"], live={"valid": True}, trade_evidence=[],
                mark="m", review_policy_id="r", issues=[])
    report = c.review([seal(snap, paths)])
    group, = report["regimes"]
    assert group["regime"] == "EXHAUSTION" and group["net_rs"] == 2130
    assert report["excluded"]["missing_rate"] == 1
    assert "signal_trig" not in json.dumps(snap["calibration234"], allow_nan=False)
    assert "_calibration_paths" not in result["details"]
    monkeypatch.setattr(evolution.cycle, "verify_open", lambda *a, **kw: ("test", []))
    spec = {"live": c.LIVE, "challengers": ["conductor_p4"]}
    card = {"day": DAY, "today": [dict(account=c.LIVE, true_fill=True, has_journal=True,
                                        net_rs=2130, trades=1, won=1, lost=0)]}
    daily, accounts_view, ev = evolution._daily(tmp_path, card, spec, [DAY])
    assert daily["calibration234"]["books"][c.LIVE]["rows"] == [
        dict(source=PULL, regime="EXHAUSTION", net=2130, rate=None)]
    assert "_calibration_paths" not in json.dumps([daily, accounts_view, ev], allow_nan=False)
    conflict, _, _ = evolution._daily(tmp_path, {"day": DAY}, spec, [DAY])
    assert not conflict["calibration234"]["books"][c.LIVE]["verified"]


def test_within_day_learning_forbidden_and_flat_not_profit():
    first = record("2026-12-28", [500, 0])
    second = record("2026-12-29", [200, 100, -300])
    original = deepcopy([first, second])
    report = c.review([first, second])
    assert original == [first, second]
    assert report["excluded"]["cold_start"] == 2
    assert [t["adaptive"] for t in report["today_scores"]] == pytest.approx([5/12]*3)
    assert [t["prior_regime"] for t in report["today_scores"]] == [2]*3
    # Changing today's first outcome cannot change its own or the later estimates.
    changed = c.review([first, record("2026-12-29", [-200, 100, -300])])
    assert [t["adaptive"] for t in changed["today_scores"]] == pytest.approx([5/12]*3)
    assert report["scores"]["shown_brier"] == pytest.approx((.36+.36+.16)/3, abs=1e-6)
    assert report["scores"]["adaptive_brier"] == pytest.approx((49+49+25)/432, abs=1e-6)
    assert report["scores"]["shown_bands"][0]["won_pct"] == 66.67
    assert report["scores"]["days_better"] == 1
    assert report["next_day"][0]["research_pct"] is None
    assert report["by_source"][OPEN] is None


def test_separate_sources_strata_and_day_omission():
    trend = record("2026-12-23", [1000], state="BREAKOUT")
    prior = record("2026-12-24", [-20, -50])
    independent = record("2026-12-28", [9999, 9999, 9999], source=OPEN)
    today = record("2026-12-29", [100])
    report = c.review([trend, prior, independent, today])
    sample, = report["today_scores"]
    assert sample["prior_other"] == 1 and sample["prior_regime"] == 2
    assert sample["adaptive"] == pytest.approx((10*5/11)/12)
    group, = [g for g in report["regimes"] if g["source"] == PULL and g["regime"] == "RANGE"]
    assert group["days"] == 2 and group["trades"] == 3 and group["worst_day_rs"] == -70
    assert group["omit_one_day_mean_rs"] == [-35, 100]
    assert report["scores"]["days"] == 2
    # The first day of losses inherited a higher prior from the trend win.
    # Their losses then depressed the estimate just before a fresh win.
    assert report["scores"]["days_better"] == 0 and report["scores"]["days_worse"] == 2
    assert report["scores"]["equal_day_delta"] != pytest.approx(
        report["scores"]["adaptive_brier"]-report["scores"]["shown_brier"])
    assert report["by_source"][OPEN] is None


def test_per_book_forward_errors_freeze_whole_day_and_ignore_other_accounts():
    days = [record("2026-12-22", [40]), record("2026-12-23", [-40], state="BREAKOUT"),
            record("2026-12-24", [2000], source=OPEN), record("2026-12-25", [5000], name="conductor_pf"),
            record("2026-12-28", [100, 100]), record("2026-12-29", [-40])]
    report = c.review(days)
    group, = [g for g in report["regimes"] if g["account"] == c.LIVE
              and g["source"] == PULL and g["regime"] == "RANGE"]
    # 28 Dec forecasts 0 and 40/3, frozen across both winners.
    # 29 Dec forecasts 50 and 440/7, so regime weighting does worse.
    assert group["forward"] == dict(days=2, trades=3, plain_mae_rs=95, regime_mae_rs=94.76,
                                    days_better=1, days_worse=1)
    assert all(x["forward"] is None for x in report["regimes"] if x != group)
    assert "mean absolute error" in str(c.present(report))


@pytest.mark.parametrize("bad", ["touch", "stale_trigger", "warmup", "missing_signal", "unresolved",
                                 "coverage", "mark", "issues", "ledger", "net", "unsealed", "still_open"])
def test_bad_closes_never_train(bad):
    snap, paths = build("2026-12-28", [400])
    t = paths[c.LIVE][0]
    a = snap["accounts"][c.LIVE]
    if bad == "touch":
        t["fill_out"] = "touch"
    elif bad == "stale_trigger":
        t["trigger_t"] += .2
    elif bad == "warmup":
        t["signal_trig"]["regime"] = "WARMING"
    elif bad == "missing_signal":
        t["signal_trig"] = None
    elif bad == "unresolved":
        t["unresolved"] = True
    elif bad == "coverage":
        a["coverage_issues"] = ["gap"]
    elif bad == "mark":
        snap["mark"] = "other"
    elif bad == "issues":
        snap["issues"] = ["open manifest unreliable"]
    elif bad == "ledger":
        a["valid"] = False
    elif bad == "net":
        a["net_rs"] += 1
    elif bad == "still_open":
        a["still_open"] = 1
    elif bad == "unsealed":
        del snap["review_policy_id"]
    report = c.review([seal(snap, paths), record("2026-12-29", [200])])
    assert report["scores"] is None
    assert len(report["regimes"]) == 1 and report["regimes"][0]["net_rs"] == 200
    assert report["next_day"][0]["trades"] == 1


@pytest.mark.parametrize("change", [dict(exit=0), dict(filled_at=0), dict(fill=None), dict(probability=55),
                                    dict(probability=float("nan")), dict(fill_basis="touch/sweep"),
                                    dict(units=65), dict(net=0), dict(contract="other"), dict(book=OPEN), None])
def test_reject_ambiguous_and_incompatible_rate_only(change):
    snap, paths = build("2026-12-28", [40])
    if change is None:
        snap["trade_evidence"] *= 2
    else:
        snap["trade_evidence"][0].update(change)
    report = c.review([seal(snap, paths), record("2026-12-29", [300])])
    assert report["scores"] is None and report["excluded"]["missing_rate"] == 1
    assert report["regimes"][0]["net_rs"] == 340
    json.dumps(report, allow_nan=False)


def test_table_not_strictly_earlier(table):
    d = json.loads(table.read_text())
    d["last"] = "2026-12-28"
    table.write_text(json.dumps(d))
    prior = record("2026-12-28", [1000])
    assert prior["calibration234"]["model"] is None
    report = c.review([prior, record("2026-12-29", [500])])
    assert report["excluded"]["model_mismatch"] == 1 and report["scores"] is None
    table.unlink()
    assert c.review([record("2026-12-29", [1])])["next_day"] == []


def test_model_signature_change_blocks_reuse_even_if_percentages_unchanged(table):
    prior = record("2026-12-28", [1000])
    x = json.loads(table.read_text())
    x["books"][PULL] = dict(won=10, n=25)
    table.write_text(json.dumps(x))
    report = c.review([prior, record("2026-12-29", [300])])
    assert report["scores"] is None and report["regimes"][0]["days"] == 2


def test_peer_outcomes_separate_from_live_and_masked():
    a, pa = build("2026-12-28", [20])
    b, pb = build("2026-12-28", [-19000], name="conductor_p4")
    a["accounts"].update(b["accounts"])
    pa.update(pb)
    report = c.review([seal(a, pa), record("2026-12-29", [30])])
    assert len(report["regimes"]) == 2
    assert report["today_scores"][0]["adaptive"] == pytest.approx(5/11)
    rows = c.present(report)
    assert len([k for k in rows if k.get("round_sensitive")]) == 1
    view = dict(round=dict(done=1, over=False, rows=[dict(account="conductor_p4")]), metrics=rows)
    visible = evolution._dashboard(view)
    assert "Other funded books" not in str(visible["metrics"])
    assert "-19,000" not in str(visible)


def test_distinct_ordered_sessions_only_and_minimums():
    days = [record((date(2026,12,21)+timedelta(days=i)).isoformat(), [100, 100]) for i in range(25)]
    with pytest.raises(ValueError):
        c.review([days[1], days[0]])
    with pytest.raises(ValueError):
        c.review([days[0], days[0]])
    assert c.review(days[:14])["next_day"][0]["research_pct"] is None
    assert c.review(days[:15])["next_day"][0]["research_pct"] == 85
    report = c.review(days)
    assert report["window"] == 20 and report["scores"]["days"] == 20
    assert report["training_window"] == 25 and report["next_day"][0]["research_pct"] == 90
    assert report["regimes"][0]["days"] == 20
    assert "Next-session study" in str(c.present(report))
    assert report["regimes"][0]["omit_one_day_mean_rs"] == [100, 100]


def test_single_trade_per_day_can_reach_the_minimum_without_lowering_it():
    days = [record((date(2026,12,21)+timedelta(days=i)).isoformat(), [100]) for i in range(105)]
    assert c.review(days[:24])["next_day"][0]["research_pct"] is None
    assert c.review(days[:25])["next_day"][0]["research_pct"] is not None
    final = c.review(days)
    assert final["scores"]["trades"] == 20
    assert final["next_day"][0]["trades"] == 100
    assert final["today_scores"][0]["prior_regime"] == 99
