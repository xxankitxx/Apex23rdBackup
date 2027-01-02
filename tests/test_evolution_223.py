"""Offline unit checks for a frozen schedule, evidence, rollover, owner control and the dashboard."""
from datetime import datetime
import json
import sys

import pytest

from apex.conductor import evolution as ev, evolution_round as er, rounds, scorecard


def spec():
    return {"name": "Round 1", "from": "2026-12-29", "sessions": 20, "live": "conductor",
            "challengers": ["conductor_pp", "conductor_pf"]}


def sample(net):
    return dict(net_rs=net, valid=True, trades=2, won=1, lost=1, max_drawdown_rs=1050,
                runners=1, full_depth_trades=1, touch_notional_rs=80000, touch_legs=1, estimated=1)


def fixture():
    r = spec()
    _, dates = er.window("2027-01-25", [r])
    assert len(dates) == 20
    rows = {day: dict(day=day, mark="aaa", issues=[], accounts={
        "conductor": sample(1000), "conductor_pp": sample(2000), "conductor_pf": sample(1000)}) for day in dates}
    return r, dates, rows


@pytest.fixture
def original_calendar(monkeypatch):
    """These archive tests model 20 uninterrupted slots beginning 29 December."""
    monkeypatch.delitem(rounds.ROUNDS[0], "interrupted_after")


def test_calendar_includes_absent_sessions_and_holiday_never_counts():
    r, dates, records = fixture()
    assert dates[0] == "2026-12-29"
    assert er.window("2027-01-26", [r])[1] == dates
    del records[dates[4]]
    result = er.assess(r, dates, records)
    assert result["over"] and result["done"] == 20 and result["eligible_days"] == 19
    # One lost session no longer voids the round (docs/225 C-01): 15 clean sessions of 20 are needed.
    assert result["passed"] == ["conductor_pp"] and result["dropped_days"] == 1 and not result["incomplete"]
    assert result["rows"][0]["ahead_rs"] == 19_000
    assert result["live_net_rs"] == 19_000
    assert dates[4] in result["issues"][0]
    for d in dates[5:10]:
        del records[d]
    few = er.assess(r, dates, records)
    assert few["eligible_days"] == 14 and few["clean_days_needed"] == 15
    assert not few["passed"] and few["incomplete"] and not few["leader"]
    assert few["rows"][0]["status"] == "Too few clean days"


def test_fresh_windows_keep_counting_but_never_promote():
    r = spec()
    custom = lambda d: True
    second, days = er.window("2027-01-18", [r], custom)
    assert second["name"] == "Round 2" and days == ["2027-01-18"] and second["continuation"]
    third, days = er.window("2027-02-08", [r], custom)
    assert third["name"] == "Round 3" and len(days) == 2
    assert third["live"] == second["live"] == r["live"] and third["challengers"] == r["challengers"]
    assert r == spec()
    explicit = dict(r, name="Registered 2", challengers=["other"])
    explicit["from"] = "2027-01-18"
    assert er.window("2027-01-19", [r, explicit], custom)[0] == explicit
    # A successor dated off the boundary starts at the boundary. It never stops the nightly count.
    explicit["from"] = "2027-01-17"
    got, days = er.window("2027-01-19", [r, explicit], custom)
    assert got["name"] == "Registered 2" and got["from"] == "2027-01-18" and days == ["2027-01-18", "2027-01-19"]
    assert "start on 2027-01-18" in er.register_notes("2027-01-10", [r, explicit], custom)[0]
    explicit["from"] = "2027-01-25"
    got, days = er.window("2027-01-26", [r, explicit], custom)
    assert got["name"] == "Round 2" and got["continuation"] and len(days) == 9
    assert "run again first" in er.register_notes("2027-01-10", [r, explicit], custom)[0]
    assert er.window("2027-02-07", [r, explicit], custom)[0]["name"] == "Registered 2"
    explicit["from"] = "2027-01-18"
    assert er.register_notes("2027-01-10", [r, explicit], custom) == []


def test_six_tests_not_early_and_measured_quality_separate():
    r, days, records = fixture()
    mid = er.assess(r, days[:-1], records)
    assert not mid["passed"] and not mid["rows"][0]["passed"]
    end = er.assess(r, days, records)
    a, b = end["rows"]
    assert end["passed"] == ["conductor_pp"] and len(a["tests"]) == 6 and all(a["tests"].values())
    # The price stress falls on both accounts: equal estimated buying leaves the lead unchanged.
    assert a["ahead_rs"] == 20000 and a["stressed_ahead_rs"] == 20000 and a["drawdown_rs"] == 1050
    assert b["stressed_ahead_rs"] == 0 and a["estimated_pct"] == 25.0
    assert a["luck_pct"] == 0.0 and b["luck_pct"] is None
    assert a["status"] == "Candidate · review concerns"
    assert a["depth_days"] == 0 and any("No matched day" in note for note in a["guard_notes"])
    assert a["runners"] == a["matched_live_runners"] == a["depth_trades"] == 20
    assert not b["passed"] and b["same"] == 20
    assert "owner's decision" in "\n".join(scorecard._round_lines(end))
    assert "Full depth" in "\n".join(scorecard._round_lines(end))


@pytest.mark.parametrize("failure", ["invalid", "gap", "unpriced", "missing", "changed", "unverified"])
def test_never_qualify_broken_comparisons(failure):
    r, days, records = fixture()
    entry = records[days[6]]
    candidate = entry["accounts"]["conductor_pp"]
    if failure == "invalid":
        candidate.update(valid=False, reasons=["Unsettled"])
    elif failure == "gap":
        candidate.update(coverage_issues=["Journal gap 1200s"])
    elif failure == "unpriced":
        candidate["net_rs"] = None
    elif failure == "missing":
        del entry["accounts"]["conductor_pp"]
    elif failure == "changed":
        entry["mark"] = "bbb"
    else:
        entry["issues"] = ["No pre-open mark"]
    final = er.assess(r, days, records)
    live_lost = failure in ("changed", "unverified")
    assert final["rows"][0]["missing_days"] == (0 if live_lost else 1) and final["rows"][0]["days"] == 19
    assert final["rows"][0]["ahead_rs"] == 19_000
    assert final["eligible_days"] == (19 if live_lost else 20) and final["dropped_days"] == int(live_lost)
    # The broken day is never counted, and one broken day in twenty no longer voids the round.
    assert final["passed"] == ["conductor_pp"]
    for d in days[7:12]:
        records[d]["accounts"]["conductor_pp"]["valid"] = False
    assert not er.assess(r, days, records)["passed"]


def test_luck_figure_is_exact_and_silent_on_few_days():
    assert er.luck_pct([100, -100, 0, 50]) is None
    assert er.luck_pct([1, 1, 1, 1, 1]) == round(100 / 32, 1)
    assert er.luck_pct([5, -1, 1, -1, 1, -1]) == round(100 * 26 / 64, 1)
    assert er.luck_pct([-5, 1, -1, 1, -1]) > 80


def test_rebaseline_keeps_earlier_days_and_names_the_change(tmp_path):
    r, days, records = fixture()
    for d in days[8:]:
        records[d]["mark"] = "bbb"
    assert er.assess(r, days, records)["eligible_days"] == 8
    with pytest.raises(ValueError):
        er.rebaseline(tmp_path, days[8], " ")
    assert er.rebaseline(tmp_path, days[8], "owner: new stop from this day") == er.rebaselines(tmp_path)
    records[days[8]]["rebaseline"] = er.rebaselines(tmp_path)[days[8]]
    moved = er.assess(r, days, records)
    assert moved["eligible_days"] == 20 and moved["rebaselined"] == [days[8] + " · owner: new stop from this day"]
    assert moved["passed"] == ["conductor_pp"]


def test_mark_covers_trading_rules_only_and_ignores_line_endings(tmp_path):
    for name, text in {"apex/config.py": "A = 1\nB = 2\n", "apex/engine/x.py": "x = 1\n",
                       "apex/conductor/rounds.py": "ROUNDS = []\nNEXT = []\nK = 1\n",
                       "apex/conductor/evolution.py": "v = 1\n", "run_apex.py": "r = 1\n"}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(text.encode())
    first = er.manifest(spec(), tmp_path)
    assert "apex/conductor/evolution.py" not in first["files"] and "run_apex.py" not in first["files"]
    (tmp_path / "apex/config.py").write_bytes(b"A = 1\r\nB = 2\r\n")
    (tmp_path / "apex/conductor/evolution.py").write_bytes(b"v = 2\n")
    (tmp_path / "apex/conductor/rounds.py").write_bytes(b"ROUNDS = [1]\nNEXT = [2]\nK = 1\n")
    assert er.manifest(spec(), tmp_path)["mark"] == first["mark"]
    (tmp_path / "apex/engine/x.py").write_bytes(b"x = 2\n")
    assert er.manifest(spec(), tmp_path)["mark"] != first["mark"]


def test_manifest_and_restart_keep_first_stamp(tmp_path, monkeypatch):
    start = datetime(2026,12,29,8,45)
    r, days = er.window("2026-12-29")
    er.capture_open(tmp_path, start)
    first, issues = er.verify_open(tmp_path, r, days[0])
    assert not issues and len(first) == 64
    er.capture_open(tmp_path, start)
    assert er.verify_open(tmp_path, r, days[0])[0] == first
    monkeypatch.setattr(rounds, "MIN_DIFFERENT", 9)
    er.capture_open(tmp_path, start)
    assert er.verify_open(tmp_path, r, days[0])[1]
    monkeypatch.setattr(rounds, "MIN_DIFFERENT", 8)
    assert er.verify_open(tmp_path, r, days[0])[1]
    # A late morning start is stamped (before the engine exists) and keeps its day.
    er.capture_open(tmp_path, datetime(2026,12,30,10,5))
    late = er.read(er.folder(tmp_path)/"open"/"2026-12-30.json")
    witnessed, notices = er.verify_open(tmp_path, er.window("2026-12-30")[0], "2026-12-30")
    assert late["late_start"] is True and witnessed == first and not notices
    # A later review cannot certify the original session under a different depth safeguard.
    monkeypatch.setattr(rounds, "MIN_DIFFERENT", 9)
    mark, issues = er.verify_open(tmp_path, er.window("2026-12-30")[0], "2026-12-30", late=True)
    assert mark is None and issues == ["Review safeguards at launch cannot be matched"]
    monkeypatch.setattr(rounds, "MIN_DIFFERENT", 8)
    mark, issues = er.verify_open(tmp_path, er.window("2026-12-30")[0], "2026-12-30", late=True)
    assert mark == witnessed and not issues
    assert er.verify_open(tmp_path, er.window("2026-12-30")[0], "2026-12-31", late=True) == (None, ["Missing launch record of the trading rules"])
    # Opening the app after the close stamps nothing and compares nothing.
    monkeypatch.setattr(er, "manifest", lambda *a: pytest.fail("No scan after the close"))
    er.capture_open(tmp_path, datetime(2026,12,31,16,30))
    assert not (er.folder(tmp_path)/"open"/"2026-12-31.json").exists()


def test_research_is_after_close_and_never_touches_orders(tmp_path, monkeypatch):
    import run_apex
    class Result:
        returncode = 0
        stdout = "Progress review published"
    calls = []
    def spy(cmd, **kwargs):
        calls.append(cmd)
        return Result()
    run_apex.scorecard_after_close(str(tmp_path), spy, "2026-12-29")
    assert calls == [[sys.executable, "-B", "-m", "apex.conductor.scorecard", "--data", str(tmp_path),
                      "2026-12-29", "--after-close"]]
    from apex import config
    monkeypatch.setattr(config, "now_ist", lambda: datetime(2026,12,29,12))
    with pytest.raises(SystemExit):
        scorecard.main(["--data", str(tmp_path), "2026-12-29", "--after-close"])
    assert list(tmp_path.iterdir()) == []


def test_archive_consistency_and_no_credit_for_missing_snapshot(tmp_path, monkeypatch, original_calendar):
    r, dates, records = fixture()
    def fake(data, card, spec, ds, late=False):
        d = card["day"]
        row = records[d]
        row.update(schema=1, live=ev._view(d, row["accounts"]["conductor"]))
        return row, {"accounts": row["accounts"]}, {}
    monkeypatch.setattr(ev, "_daily", fake)
    base = er.folder(tmp_path)
    for d in dates:
        result, view = ev.publish(tmp_path, {"day": d})
        if d != dates[-1]:
            assert not result["passed"]
    assert view["round"]["passed"] == ["conductor_pp"]
    assert len(view["trend"]) == 20 and len(view["round"]["rows"][0]["daily"]) == 20
    assert ev.saved_round(tmp_path, d)["over"]
    assert er.read(base / "latest.json")["day"] == d
    with pytest.raises(ValueError):
        ev.publish(tmp_path, {"day": dates[-2]})
    assert er.read(base / "latest.json")["day"] == d
    # A session whose review never ran is filled in once from its journals; latest stays on the newest day.
    (base/"days"/(dates[3]+".json")).unlink()
    assert ev.missed_days(tmp_path, d) == [dates[3]]
    filled, _ = ev.publish(tmp_path, {"day": dates[3]})
    assert filled["done"] == 4 and er.read(base / "latest.json")["day"] == d and not ev.missed_days(tmp_path, d)
    with pytest.raises(ValueError, match="backdated"):
        ev.publish(tmp_path, {"day": dates[3]})
    # Invalidate a saved session (and recompute with the same final date).
    p = base/"days"/(dates[0]+".json")
    doc = json.loads(p.read_bytes())
    doc["accounts"]["conductor"]["net_rs"] = 1
    er.write(p, doc)
    result, view = ev.publish(tmp_path, {"day": d})
    assert result["eligible_days"] == 19 and result["dropped_days"] == 1 and not result["incomplete"]
    assert result["passed"] == ["conductor_pp"] and result["confirmed"] == []
    assert len(ev._history(base, "2027-01-27")) == 1
    assert ev._previous_passed(base, er.window("2027-01-27")[0]) == ["conductor_pp"]


def test_probability_comparison_is_strictly_forward_and_score_version_specific():
    d1 = dict(day="2026-12-24", live={"valid":True}, score_version="v1",
              trade_evidence=[dict(book="x", probability=20, net=10, points={"flow":1})])
    d2 = dict(day="2026-12-28", live={"valid":True}, score_version="v2",
              trade_evidence=[dict(book="x", probability=30, net=-5, points={"flow":-1})])
    m = ev._learning([d1,d2],d2)
    assert "0.090 vs 0.444" == m[0]["value"] and "coin toss scores 0.250" in m[0]["note"]
    assert m[1]["for_net"] == "—" and "-5.00" in m[1]["against_net"]
    d2["live"]["valid"] = False
    assert not ev._learning([d1,d2],d2)


def test_gateway_uses_only_bounded_report(tmp_path, monkeypatch):
    from apex import gateway
    monkeypatch.setattr(gateway.config, "DATA_DIR", str(tmp_path))
    assert gateway.evolution().status_code == 204
    path = er.folder(tmp_path)/"latest.json"
    er.write(path, {"schema":1, "day":"2026-12-28","round":{}, "live":{}})
    assert json.loads(gateway.evolution().body)["schema"] == 1
    path.write_bytes(b"{")
    assert gateway.evolution().status_code == 503
    path.write_bytes(b" "*(ev.MAX_VIEW+1))
    assert gateway.evolution().status_code == 503


def test_missed_close_archived_and_corrupt_archive_does_not_stop_next_session(tmp_path, original_calendar):
    base = er.folder(tmp_path)
    r, dates, records = fixture()
    for d in dates[:-1]:
        data = dict(records[d], schema=1)
        er.write(base / "days" / (d + ".json"), dict(data, digest=er._digest(data)))
    later, ds = er.window("2027-01-27")
    assert ds == ["2027-01-27"] and later["name"] == "Round 2"
    ev._finish_missed_windows(base, later)
    end = base/"closed"/"2027-01-25.json"
    result = er.read(end)
    assert result["dropped_days"] == 1 and result["eligible_days"] == 19 and result["passed"] == ["conductor_pp"]
    er.write(end, {"over":True,"last_day":dates[-1]})
    assert "Unreadable" in ev._history(base, ds[0])[0]["decision"]
    er.write(base/"reviews"/"2027-01-25.json", {"dashboard":None})
    assert ev.saved_round(tmp_path, dates[-1]) is None


def test_preserve_verified_session_on_manual_restart_and_broken_latest(tmp_path, monkeypatch):
    _, dates, records = fixture()
    def fake(data, card, spec, ds, late=False):
        d = card["day"]
        row = records[d]
        row.update(schema=1, live=ev._view(d, row["accounts"]["conductor"]))
        return row, {"accounts": row["accounts"]}, {}
    monkeypatch.setattr(ev, "_daily", fake)
    base, d = er.folder(tmp_path), dates[1]
    ev.publish(tmp_path, {"day":d})
    closed = base/"days"/(d+".json")
    before = closed.read_bytes()
    records[d]["issues"] = ["Launch mark differs"]
    with pytest.raises(ValueError, match="Conflicting"):
        ev.publish(tmp_path, {"day":d})
    (base/"latest.json").write_bytes(b"{")
    with pytest.raises(ValueError, match="backdated"):
        ev.publish(tmp_path, {"day":d[:8] + "28"})
    assert before == closed.read_bytes()
    # A day once recorded with a fault is not made clean by a rerun.
    faulty = dates[2]
    records[faulty]["issues"] = ["Launch record missing"]
    ev.publish(tmp_path, {"day":faulty})
    records[faulty]["issues"] = []
    ev.publish(tmp_path, {"day":faulty})
    assert json.loads((base/"days"/(faulty+".json")).read_bytes())["issues"] == ["Launch record missing"]
    closed.write_bytes(b"{}")
    assert ev.saved_round(tmp_path,d) is None


def test_no_false_zero_on_strip_or_credit_for_missing_accounts(tmp_path):
    from apex import gateway
    lead, idle = sample(50), dict(sample(0), trades=0)
    ev._check_account_card({"today":[]}, {"conductor":lead, "conductor_pp":idle})
    assert not lead["valid"] and idle["valid"]
    for idx, bad in enumerate([{"has_journal":False},{"bad_lines":1},{"still_open":1},{"repeated":1}]):
        d = f"2026-12-{25+idx}"
        er.write(tmp_path/("scorecard_"+d+".json"),
                 {"day":d, "today":[dict(bad,account="conductor",net_rs=0)]})
        assert gateway.record_summary(str(tmp_path))["last"]["net_rs"] is None


def test_rolling_change_requires_ten_consecutive_verified_reviews(original_calendar):
    _, dates, rows = fixture()
    for i, d in enumerate(dates):
        a = rows[d]["accounts"]["conductor"]
        a["net_rs"] = 1 if i < 5 else 2
        rows[d]["live"] = ev._view(d, a)
    series = list(rows.values())[:10]
    assert "₹+5.00" in ev._weekly(series)[2]
    assert "withheld" in ev._weekly(series[:1]+list(rows.values())[2:11])[2]
    series[2]["issues"] = ["gap"]
    assert "withheld" in ev._weekly(series)[2]


def test_bid_peak_evidence_attaches_to_exact_trade_only_and_keeps_zero_odds():
    t = dict(book="b", contract="k", filled_at=1.02, net=-2, probability=0,
             full_bid_peak=32, peak_at="09:30:20", bid_samples=5, before="Mixed", five_pct_run=3, five_pct_span_s=2)
    single = dict(identity=("b","k",1.02), impact_rs=-2, detail="", kind="Loss", paid_rs=600)
    ev._attach_trade_evidence([single], [dict(t, five_pct_run=1)])
    assert single["kind"] == "Loss"
    a = dict(identity=("b","k",1.02), impact_rs=-2, detail="", kind="Loss", paid_rs=600)
    b = dict(a,identity=("b","k",1.01))
    # A peak under 5 % of the money paid is noise, not a profit given back (28 Dec: +584 for 8 seconds).
    small = dict(a, paid_rs=100000)
    ev._attach_trade_evidence([small], [t])
    assert small["kind"] == "Loss"
    ev._attach_trade_evidence([a,b], [t])
    assert a["kind"] == "Reversal" and "09:30:20" in a["detail"] and "0.0%" in a["detail"]
    assert "unavailable" in b["detail"] and b["kind"] == "Loss" and "identity" not in b


def test_fifteen_session_reminder_and_missing_journal_entire_pipeline(tmp_path, monkeypatch):
    from apex import config, gateway
    r, days, records = fixture()
    active = er.assess(r, days[:15], records)
    assert not active["next_registered"] and "next round is not registered" in "\n".join(scorecard._round_lines(active))
    monkeypatch.setattr(config, "now_ist", lambda: datetime(2026,12,29,16))
    d = days[0]
    assert scorecard.main(["--data", str(tmp_path), d, "--after-close"]) == 0
    v = er.read(er.folder(tmp_path)/"latest.json")
    assert v["round"]["dropped_days"] == 1 and v["round"]["done"] == 1 and v["live"]["net_rs"] is None
    assert not v["round"]["passed"] and not v["round"]["incomplete"]
    assert v["next"][0]["name"] == "This round" and v["next"][-1]["status"] == "Not tested again"
    strip = gateway.record_summary(str(tmp_path/"conductor"/"scorecards"))
    assert not strip["last"]["net_rs"] and strip["round"]["done"] == 1


def test_scorecard_is_saved_before_the_review_and_survives_its_failure(tmp_path, monkeypatch):
    from apex import config
    monkeypatch.setattr(config, "now_ist", lambda: datetime(2026,12,29,16))
    monkeypatch.setattr(ev, "publish", lambda *a: (_ for _ in ()).throw(RuntimeError("boom")))
    assert scorecard.main(["--data", str(tmp_path), "2026-12-29", "--after-close"]) == 0
    saved = json.loads((tmp_path/"conductor"/"scorecards"/"scorecard_2026-12-29.json").read_bytes())
    assert saved["round"]["name"] == "Round 1" and "eligible_days" not in saved["round"]
    # a fault inside the review's own lookup does not cost the scorecard its round section either
    monkeypatch.setattr(ev, "saved_round", lambda *a: (_ for _ in ()).throw(RuntimeError("boom")))
    assert scorecard.build("2026-12-29", str(tmp_path), {})["round"]["name"] == "Round 1"


def test_ideas_ledger_ranks_by_measured_cost_and_never_relists_a_closed_idea():
    from apex.conductor import ideas
    q = ideas.queue({"giveback_rs": 9000, "entry_rs": 5000, "idle_min": 300}, 2)
    assert [x["id"] for x in q[:3]] == ["W-giveback", "W-entry", "W-idle"]
    assert "Rs 9,000 over 2 reviewed sessions" in q[0]["status"] and "300 min" in q[2]["status"]
    shown = {x["id"] for x in q}
    assert not shown & {x["id"] for x in ideas.LEDGER if x["status"] in ("rejected", "testing")}
    assert len({x["id"] for x in ideas.LEDGER}) == len(ideas.LEDGER) and len(ideas.closed()) >= 15
    assert all(x["status"] in ("waiting", "testing", "rejected", "lead", "adopted") for x in ideas.LEDGER)
    monkey = dict(id="A", day="2026-12-01", who="x", status="adopted", idea="i", watch="entry_rs", since="2026-12-29")
    ideas.LEDGER.append(monkey)
    try:
        f = ideas.followups([("2026-12-24", {"entry_rs": 100}), ("2026-12-28", {"entry_rs": 300}), ("2026-12-29", {"entry_rs": 50})])
    finally:
        ideas.LEDGER.remove(monkey)
    assert f == [dict(id="A", idea="i", figure="Buy minus in-spread print", since="2026-12-29",
                      before=200, after=50, days_before=2, days_after=1)]


def test_health_notice_only_when_clearly_worse_than_recent_days():
    day = lambda v: dict(day="d", health=dict(slow_pct=v), live={"valid": True})
    rows, notes = ev._health([day(1), day(1.2), day(.8), day(1.1)])
    assert rows[0]["label"].startswith("Slow engine") and not notes
    assert "Check the machine" in ev._health([day(1), day(1.2), day(.8), day(3.3)])[1][0]
    assert "Early warning" in ev._health([day(1), day(9)])[1][0]


def test_refusal_evidence_counts_exact_trigger_once_without_adding_peers():
    from apex.conductor.evolution_accounts import _refusal_evidence
    accts = {k:dict(valid=True, coverage_issues=[]) for k in ("a","b","c")}
    accts["a"]["_blocks"] = [("book","k",t,"gate") for t in (1,1,2,3,4,5)]
    def fill(time, net):
        return {"src":"book", "key":"k", "journal_trigger":time, "t_in":time+.3, "net_rs":net}
    paths = {"a":[], "b":[fill(1,100),fill(2,-2),fill(3,20),fill(4.01,9)],
             "c":[fill(1,20),fill(3,-5),dict(fill(5,100),src="wrong")]}
    assert _refusal_evidence(accts, paths, list(accts)) == [
        dict(account="a",reason="gate",total=5,won=1,lost=1,mixed=1,unknown=2)]
