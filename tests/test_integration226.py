"""Saved reports and paper journals only. No engine, tape reader, or market subscription."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from apex import gateway
from apex.conductor import evolution as ev, evolution_round as cycle, scorecard, ideas


DATA = Path(__file__).resolve().parents[1] / "data"
DAYS = ("2026-12-24", "2026-12-28")


def test_ledger_to_dashboard_both_saved_sessions_in_order(tmp_path, monkeypatch):
    """Use every real input. Redirect only the generated reports, never replace a calculation."""
    if not all((DATA / "evidence" / (d + ".jsonl")).is_file() for d in DAYS):
        pytest.skip("Original observer records absent")
    target = tmp_path / "conductor" / "evolution"
    monkeypatch.setattr(cycle, "folder", lambda data: target)
    monkeypatch.setattr(gateway.config, "DATA_DIR", str(tmp_path))
    for day, net in zip(DAYS, (18631.08, 13870.18)):
        card = scorecard.build(day, str(DATA), {})
        ev.publish(DATA, card)
        out = json.loads(gateway.evolution().body)
        record = ev._summary(target, day)
        assert record["live"] == out["live"] and out["day"] == day
        assert out["live"]["net_rs"] == net and out["live"]["trades"] == 4
        assert not out["round"]["done"] and "leader" not in out["round"]
        assert all("daily" not in x and "tests" not in x for x in out["round"]["rows"])
        report = cycle.read(target/"reviews"/(day+".json"))
        obs = report["evidence"]["observer"]
        assert record["leaks"]["idle_min"] == report["evidence"]["funnel"]["eligible_quiet_minutes"]
        guard = report["evidence"]["guard"]
        assert record["review_version"] == ev._review_version()
        if day == DAYS[0]:
            assert record["leaks"]["entry_rs"] == 9.75 and record["idle_pct"] is None
            assert guard["unmatched"] and record["health"]["blackout_min"] is None
            assert report["details"]["outside_holds"]["distinct"] == 25
            assert record["accounts"][ev.LIVE]["coverage_issues"]
            assert not record.get("observations")
            continue
        assert len(out["shadow"]) == 24 and len(out["scores"]) == 7
        assert len(out["trend"]) == 2 and len(out["cases"]) >= 4
        assert [c["kind"] for c in out["cases"][:4]] == ["Win", "Loss", "Loss", "Runner"]
        assert obs["graded_before"] == 3 and obs["fills"] == 0 and obs["sales"] == 3
        assert obs["held"] == 3824 and obs["graded"] == 2193 and obs["outside_band"] == 1427
        assert obs["longest_gap_s"] == 34.015 and record["idle_pct"] == pytest.approx(.22198,abs=.00001)
        assert round(guard["observed_s"],1)==296.3 and guard["held"] == 2 and guard["complete"]
        assert record["health"]["looks_s"] == 8.30
        assert record["leaks"]["entry_rs"] is None and record["leaks"]["exit_rs"] == 396.5
        assert record["leaks"]["idle_min"] == 253.0 and record["health"]["observers"] == 10
        assert report["details"]["outside_holds"]["distinct"] == 65
        quotes = report["details"]["entry_quotes"]
        assert sum(x["gap_rs"] for x in quotes if x["far"]) == 5356
        assert all(x["short"] for x in quotes)
        assert record["observations"]["version"]
        assert report["evidence"]["observations"]["horizons"]["5m"]["spaced"] == 75
        assert report["evidence"]["observations"]["horizons"]["15m"]["spaced"] == 24


def test_hard_timeout_after_plain_ledger_is_safe(tmp_path):
    """Actually terminate a sleeping publication child after the real ledger write."""
    day = DAYS[1]
    paper = tmp_path/"paper"
    src = DATA/"paper"/f"conductor_{day}.jsonl"
    if not src.is_file():
        pytest.skip("Original closed paper journal absent")
    paper.mkdir()
    shutil.copyfile(src, paper/src.name)
    assert tmp_path.resolve() != DATA.resolve()
    child = """
from apex.conductor import evolution, scorecard
from apex import config
from datetime import datetime
import sys,time
def stalled(*a,**kw):
    print('PAST_LEDGER',flush=True)
    time.sleep(10)
config.now_ist = lambda: datetime(2026,12,29,16)
evolution.publish = stalled
scorecard.main(['--data',sys.argv[1],'2026-12-28','--after-close'])
"""
    with pytest.raises(subprocess.TimeoutExpired) as err:
        subprocess.run([sys.executable, "-B", "-u", "-c", child, str(tmp_path)], cwd=DATA.parent,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
    assert b"PAST_LEDGER" in (err.value.stdout or b"")
    body = gateway.record_summary(str(tmp_path/"conductor"/"scorecards"))
    assert body["last"]["net_rs"] == 13870.18


def test_strip_blind_pending_and_partial(tmp_path):
    stub = dict(day=DAYS[1], today=[dict(net_rs=50)], round=dict(name="Round", over=False,
                review_pending=True, passed=["test"], leader="x", leader_ahead_rs=333))
    p = tmp_path/("scorecard_"+DAYS[1]+".json")
    cycle.write(p, stub)
    row = gateway.record_summary(str(tmp_path))
    assert row["round"]["review_pending"] and not row["round"]["passed"] and "leader" not in row["round"]
    cycle.write(p, dict(stub, interim=True))
    partial = gateway.record_summary(str(tmp_path))
    assert partial["interim"] and not partial["last"] and not partial["record"] and "round" not in partial


def test_idle_signs_and_ruled_out_matches():
    days = [f"2026-12-{i:02}" for i in range(1,21)]
    r = dict(eligible_dates=days,done=20,rows=[dict(daily=[dict(day=d) for d in days[:-2]])])
    recs = [dict(day=d,idle_pct=1 if i<15 else 0) for i,d in enumerate(days)]
    m = ev._idle_summary(recs,r)[0]
    assert "15 positive" in m["value"] and "2 unavailable" in m["value"] and "sign test" in m["note"]
    assert "Insufficient" in ev._idle_summary(recs[4:],r)[0]["note"]


def test_joint_slowdown_warns_on_second_close():
    a = dict(health=dict(slow_pct=.18, gaps=138, observers=1))
    b = dict(health=dict(slow_pct=1.75, gaps=4250, observers=10))
    assert "Early warning" in ev._health([a,b])[1][0]
    assert not ev._health([b,a])[1]


def test_no_reversal_on_missing_or_isolated_observation():
    row = dict(kind="Reversal", detail="", impact_rs=-50, paid_rs=1000, identity=("b","k",0))
    case = dict(row)
    ev._attach_trade_evidence([case], [])
    assert case["kind"] == "Loss"
    for length, expected in ((1, "Loss"), (2, "Loss"), (3, "Reversal")):
        case = dict(row)
        trade = dict(book="b",contract="k",filled_at=0,net=-50,full_bid_peak=51,peak_at="10:00",bid_samples=3,
                     five_pct_run=length, five_pct_span_s=length-1)
        ev._attach_trade_evidence([case], [trade])
        assert case["kind"] == expected


def test_past_constant_and_shadow_deterioration():
    days = [dict(day=str(i),mark="p",live={"valid":True}, trade_evidence=[dict(book="A",net=i,probability=45)],
                 shadow=[dict(name="A",rule="A",delta_rs=10 if i<3 else -10)]) for i in range(6)]
    assert "No variation" in ev._learning(days,days[-1])[0]["value"]
    assert "deteriorated" in ev._shadow_history(days)[0]["note"]
    days[0]["mark"] = "q"
    assert "deteriorated" not in ev._shadow_history(days)[0]["note"]


def test_idea_retention_and_duplicate_proposal(monkeypatch):
    adopted = dict(status="adopted",watch="entry_rs",since="025",id="A",idea="Gap cost")
    fake = dict(status="waiting",id="Z",day="today",who="test",idea="GAP-cost!",measure="gap")
    monkeypatch.setattr(ideas,"LEDGER",[adopted,fake])
    assert not ideas.queue()
    follow = ideas.followups([(f"{i:03}",{"entry_rs":i}) for i in range(200)])[0]
    assert follow["before"] == 14.5 and follow["after"] == 34.5
