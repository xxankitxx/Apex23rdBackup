"""Doc 225 follow-up. Closed-paper journals only. All outputs in pytest temporary directories."""
from datetime import datetime
from itertools import product
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest

from apex import config
from apex.conductor import evolution as ev, evolution_round as er, rounds, scorecard
import run_apex


DAY = "2026-12-29"
LIVE = [4000,-6000,9000,-5000,0,12000,-8000,3000,-4000,15000,-7000,2000,-3000,6000,-9000,0,8000,-5000,5000,-2000]


@pytest.fixture(autouse=True)
def sandbox_scorecards(tmp_path, monkeypatch):
    monkeypatch.setenv("APEX_DATA", str(tmp_path))
    monkeypatch.setattr(scorecard, "default_data_dir", lambda: str(tmp_path))


def series(alternative, estimated=()):
    spec, days = er.window("2027-02-01")  # first full 20-session comparison after Doc 252
    rows = {}
    for i, d in enumerate(days):
        def ledger(net):
            return dict(valid=True, net_rs=net, trades=1, touch_legs=int(i in estimated),
                        full_depth_trades=int(i not in estimated),
                        touch_notional_rs=85000 if i in estimated else 0)
        accts = {"conductor":ledger(LIVE[i]), "conductor_pp":ledger(alternative[i])}
        rows[d] = dict(day=d, mark="same", accounts=accts, issues=[])
    return spec, days, rows


def test_doc225_raw_screen_counterexamples_do_not_earn_unguarded_confirmation():
    tail = [16000,-6000,20000,-5000,0,22000,-30000,3000,-4000,24000,-8000,2000,500,6000,-11000,0,8000,-5000,5000,-2000]
    cents = [round(v + (0.05 if i < 5 else -0.01 if i < 8 else 0),2) for i, v in enumerate(LIVE)]
    estimates = [v+d for v,d in zip(LIVE, [14000,13000,300,300,300,-500,-500,-500]+[0]*12)]
    for example, message in ((tail,"Worst matched loss"), (cents,"basis point"), (estimates,"without estimated fills")):
        r = er.assess(*series(example, (0,1)))
        row = r["rows"][0]
        assert row["passed"] and len(row["tests"]) == 6
        assert any(message in reason for reason in row["guard_notes"])
        assert row["execution_unverified"] and row["estimated_pct"] == 5
        assert row["depth_days"] == 18 and row["ahead_rs"] == row["stressed_ahead_rs"]
        if example == cents:
            assert row["ahead_rs"] == .22 and row["adjusted_pct"] > 5
        if example == estimates:
            assert row["depth_ahead_rs"] == -600


def test_sign_flip_counts_integer_paise_with_small_workspace():
    cents = [7, 5, -2, -3, 2, 1, 1, -1, 4, 0]
    brute = [sum(x*s for x,s in zip(cents, signs)) for signs in product((-1,1), repeat=len(cents))]
    exact = 100*sum(v >= sum(cents) for v in brute)/len(brute)
    assert er._sign_flip_pct([v/100 for v in cents]) == exact
    assert er._sign_flip_pct([1]*24) == 100/2**24


def test_version_drift_on_defective_first_day_never_poisons_valid_days():
    spec, days, rows = series([x+1000 for x in LIVE])
    rows[days[0]].update(mark="different", issues=["Modified"])
    result = er.assess(spec,days,rows)
    assert result["eligible_days"] == 19 and result["policy_id"] == "same"
    assert result["passed"] == ["conductor_pp"]
    rows[days[-1]].update(mark="v2", rebaseline="manual")
    mixed = er.assess(spec,days,rows)
    assert mixed["policy_id"] is None and mixed["rows"][0]["guard_notes"]


def test_no_interim_round_results_in_report_or_early_pass_flags():
    spec, days, rows = series([v+1000 for v in LIVE])
    slim = {k:{d:rows[d]["accounts"][k] for d in days} for k in ("conductor","conductor_pp")}
    mid = rounds.standing(spec,slim,days[16])
    assert all(mid["rows"][0]["tests"].values()) and not mid["rows"][0]["passed"]
    text = "\n".join(scorecard._round_lines(er.assess(spec,days[:17],rows)))
    assert "17 of 17" in text and "next round is not registered" in text
    assert "Ahead of live" not in text and "Tests passed" not in text and "₹" not in text


def test_unchanged_successor_has_same_policy_but_changed_override_file_is_detected(tmp_path,monkeypatch):
    one, _ = er.window(DAY)
    two, _ = er.window("2027-01-27")
    pool = tmp_path/"override.json"
    pool.write_text("{}")
    monkeypatch.setenv("APEX_POOL_FILE", str(pool))
    version = er.manifest(one)["mark"]
    assert er.manifest(two)["mark"] == version
    pool.write_text('{"changed":1}')
    assert er.manifest(one)["mark"] != version


def test_corrupt_late_stamp_cannot_enter_a_round_and_fast_restart_does_not_rescan(tmp_path, monkeypatch):
    spec,_ = er.window(DAY)
    er.capture_open(tmp_path,datetime(2026,12,29,8,40))
    monkeypatch.setattr(er,"manifest",lambda *a,**k:pytest.fail("Unchanged restart rescanned sources"))
    er.capture_open(tmp_path,datetime(2026,12,29,11,40))
    path = er.folder(tmp_path)/"open"/(DAY+".json")
    stamp = er.read(path)
    stamp["mark"] = "changed"
    er.write(path,stamp)
    mark,issues = er.verify_open(tmp_path,spec,DAY,late=True)
    assert not mark and issues


def test_multiple_proposals_disclose_effective_winner_even_after_the_requested_date():
    first = {k: v for k, v in rounds.ROUNDS[0].items() if k != "interrupted_after"}
    one = dict(first,name="A", **{"from":"2027-01-02"})
    two = dict(first,name="B", **{"from":"2027-01-03"})
    notes = er.register_notes("2027-01-06",[first,one,two])
    assert "Only B" in notes[0] and "2027-01-27" in notes[1]
    assert er.window("2027-01-27", [first,one,two])[0]["name"] == "B"


@pytest.mark.parametrize("opening,ended,expected", [
    ("2026-12-29T08:00", "2026-12-29T15:45", ("2026-12-29",True)),
    ("2026-12-29T08:00", "2026-12-29T12:50", ("2026-12-29",False)),
    ("2026-12-29T08:00", "2026-12-30T12:50", ("2026-12-30",False)),
    ("2026-12-29T08:00", "2026-12-30T01:00", ("2026-12-29",True)),
    ("2026-12-26T08:00", "2026-12-26T12:00", (None,False)),
    ("2026-12-26T08:00", "2026-12-26T16:00", (None,False)),
    ("2026-12-29T08:00", "2026-12-29T08:01", (None,False)),
])
def test_stop_date_on_holiday_or_early_close(opening, ended, expected):
    assert run_apex._stopped_session(config, datetime.fromisoformat(opening), datetime.fromisoformat(ended)) == expected


def test_early_stop_marks_its_own_date_and_does_not_publish_pending_result(tmp_path,monkeypatch):
    monkeypatch.setattr(ev,"publish",lambda *a,**kw:pytest.fail("No after-close review on early shutdown"))
    def spy(cmd, **kwargs):
        assert cmd[4:] == ["--data", str(tmp_path), DAY, "--interim"]
        assert scorecard.main(cmd[4:]) == 0
        return SimpleNamespace(returncode=0, stdout="Saved")
    run_apex.scorecard_after_close(str(tmp_path),spy,partial_day=DAY)
    path = tmp_path/"conductor"/"scorecards"/f"scorecard_{DAY}.json"
    card = json.loads(path.read_bytes())
    assert card["interim"] and not card["live_reconciled"]
    assert card["round"]["review_pending"] and not card["round"]["passed"]


def test_shutdown_reports_last_error_even_after_successful_backfill(tmp_path,capsys):
    def spy(cmd,**kwargs):
        return SimpleNamespace(returncode=0, stdout="Ledger saved\nProgress review filled in for earlier\nProgress review failed today")
    run_apex.scorecard_after_close(str(tmp_path),spy,DAY)
    text = capsys.readouterr().out
    assert "filled in for earlier" in text and "failed today" in text


@pytest.mark.parametrize("day,net", [("2026-12-24",18631.08),("2026-12-28",13870.18)])
def test_completed_paper_journals_survive_failure_before_progress(tmp_path,monkeypatch,day,net):
    src = Path(__file__).resolve().parents[1]/"data"/"paper"/f"conductor_{day}.jsonl"
    if not src.is_file():
        pytest.skip("Original closed paper journal unavailable on this installation")
    paper = tmp_path/"paper"
    paper.mkdir()
    shutil.copyfile(src, paper/src.name)
    monkeypatch.setattr(config,"now_ist",lambda:datetime(2026,12,29,16))
    output = tmp_path/"conductor"/"scorecards"/f"scorecard_{day}.json"
    checked = []
    def fail(*args, **kwargs):
        checked.append(json.loads(output.read_bytes())["day"])
        raise TimeoutError("Injected after ledger save")
    monkeypatch.setattr(ev,"publish",fail)
    assert scorecard.main(["--data",str(tmp_path),day,"--after-close"]) == 0
    assert checked == [day]
    live = next(row for row in json.loads(output.read_bytes())["today"] if row["account"] == "conductor")
    assert live["trades"] == 4 and live["net_rs"] == net


def test_rerun_cannot_replace_existing_review_on_failure(tmp_path,monkeypatch):
    base=tmp_path/"conductor"/"scorecards"
    output=base/f"scorecard_{DAY}.json"
    er.write(output,dict(day=DAY, round={"eligible_days":1}))
    prior=output.read_bytes()
    monkeypatch.setattr(config,"now_ist",lambda:datetime(2026,12,29,16))
    monkeypatch.setattr(ev,"publish",lambda *a,**kw: (_ for _ in ()).throw(RuntimeError("conflicting")))
    assert scorecard.main(["--data",str(tmp_path),DAY,"--after-close"]) == 0
    assert output.read_bytes() == prior


def test_crash_on_twentieth_day_never_publishes_a_raw_journal_pass(tmp_path, monkeypatch):
    spec, days, rows = series([x+1000 for x in LIVE])
    accounts = {k:{d:rows[d]["accounts"][k] for d in days} for k in ("conductor","conductor_pp")}
    unverified = rounds.standing(spec, accounts, days[-1])
    assert unverified["passed"] == ["conductor_pp"]
    monkeypatch.setattr(rounds,"standing",lambda *args, **kwargs:unverified)
    monkeypatch.setattr(ev,"saved_round",lambda *a:None)
    card = scorecard.build(days[-1],str(tmp_path))
    fallback = card["round"]
    assert not fallback["passed"] and not fallback["over"] and not fallback["leader"]
    assert not any(v["passed"] for v in fallback["rows"])
    assert "Reconciliation pending" in scorecard.render(card)


def test_missed_evening_uses_its_launch_record_even_when_latest_is_older(tmp_path,monkeypatch):
    invoked = []
    def observe(base,card,*,late=False,defer_close=False):
        invoked.append((card["day"],late,defer_close))
        raise TimeoutError("Injected failure after checking launch mode")
    monkeypatch.setattr(ev,"publish",observe)
    monkeypatch.setattr(ev,"missed_days",lambda *a:[DAY])
    monkeypatch.setattr(config,"now_ist",lambda:datetime(2026,12,30,16))
    assert scorecard.main(["--data",str(tmp_path),"2026-12-30","--after-close"]) == 0
    assert invoked == [("2026-12-30",False,True),(DAY,True,False),("2026-12-30",False,False)]


def test_forecast_change_during_session_rejected_even_when_same_policy(tmp_path,monkeypatch):
    er.capture_open(tmp_path,datetime(2026,12,29,8))
    spec, _ = er.window(DAY)
    monkeypatch.setattr(er,"_session_inputs",lambda d:{"forecast":"replaced"})
    mark, issues = er.verify_open(tmp_path,spec,DAY)
    assert not mark and issues
