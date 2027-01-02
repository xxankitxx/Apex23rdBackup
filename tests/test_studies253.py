"""Generated observer outputs only. Never uses market files or the trading engine."""
import copy
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from apex.conductor import evolution_studies as studies


def node(*args):
    if not shutil.which("node"):
        pytest.skip("requires Node for generated observer data")
    return json.loads(subprocess.check_output(["node", *args], cwd=Path(__file__).parent, timeout=45))


@pytest.fixture(scope="module")
def exits():
    return node("exit253.cjs", "--json")


@pytest.fixture(scope="module")
def calls():
    return node("entry253.cjs", "--json", "CE")


def observations(a, e):
    d = a["day"]
    start = studies._time(d, "09:15")
    end = studies._time(d, "15:45")
    header = dict(kind="start", day=d, at=start, policy=studies.POLICY, method="a"*24, build="test", settings=a["settings"],
                  trial=True, proof="2026-12-22", partial=False, close="15:45", cash=a["settings"]["start"])
    body = sorted(copy.deepcopy(a["rows"]+e["rows"]), key=lambda x: x["at"])
    footer = dict(kind="finish", day=d, at=end, summary=dict(day=d, at=end, ended=True, partial=False,
                  trial=True, broken=0, minutes=0, entry=a["x"], exit=e["summary"]))
    return [dict(r, seq=i, v=1) for i, r in enumerate([header]+body+[footer], 1)]


def journal(tmp, rows):
    dst = tmp / "sample.jsonl"
    dst.write_text("".join(json.dumps(r)+"\n" for r in rows), encoding="utf-8")
    return dst


@pytest.mark.parametrize("side", ["CE", "PE"])
def test_independent_verifier_reads_real_js_events(tmp_path, exits, side):
    a = node("entry253.cjs", "--json", side)
    rows = observations(a, exits)
    v = studies.review(journal(tmp_path, rows), a["day"], exits["trades"])
    assert v["clean"] and v["exits"]["matched"] == 1
    assert v["exits"]["lossAvoided"] == 1 and v["exits"]["deltaPaise"] == 951669
    assert v["signals"][0]["pct"] > 0 > v["signals"][0]["controlPct"]
    assert v["signals"][0]["control"]


def test_auction_exemption_requires_finalized_prior_frame(tmp_path, calls, exits):
    rows = observations(calls, exits)
    day = calls["day"]
    closing = studies._time(day, "15:30")
    summary = rows[-1]["summary"]
    summary.update(afterCloseGaps=2, finalizedAt=closing, firstAfterCloseGap=closing+30)
    assert studies.review(journal(tmp_path, rows), day, exits["trades"])["clean"]
    for field, bad in [("finalizedAt", None), ("finalizedAt", closing-1),
                       ("firstAfterCloseGap", closing), ("firstAfterCloseGap", closing+901),
                       ("afterCloseGaps", -1)]:
        old = summary[field]
        summary[field] = bad
        with pytest.raises(ValueError):
            studies.review(journal(tmp_path, rows), day, exits["trades"])
        summary[field] = old


@pytest.mark.parametrize("kind,key,value", [
    ("fbSignal", "control", None), ("fbSignal", "rank", "1"), ("fbSignal", "spread", 9),
    ("fbSignal", "spot", 1), ("fbSignal", "supportNow", 0), ("fbSignal", "level", 1),
    ("fbSignal", "signal", 0), ("fbSignal", "trial", False),
    ("fbFill", "qty", 65), ("fbFill", "depthAt", 1), ("fbFill", "fee", 0),
    ("fbFill", "asks", [[1,1000000]]), ("fbFill", "debit", 1),
    ("fbResult", "net", 200000), ("fbResult", "returnPct", 100), ("fbResult", "due", 2),
    ("protect_open", "buyFee", 0), ("protect_signal", "floor", 20),
    ("protect_fill", "altExit", 1), ("protect_fill", "altSellQuote", 7),
    ("protect_end", "baseNet", 50), ("protect_end", "runnerLost", True),
    ("protect_end", "delta", 0), ("start", "partial", True), ("finish", "seq", 1)
])
def test_tampering_never_earns_an_observation(tmp_path, calls, exits, kind, key, value):
    rows = observations(calls, exits)
    next(r for r in rows if r["kind"] == kind)[key] = value
    with pytest.raises(ValueError):
        studies.review(journal(tmp_path, rows), calls["day"], exits["trades"])


def test_torn_and_incomplete(tmp_path, calls, exits):
    r = observations(calls, exits)
    dst = journal(tmp_path, r)
    dst.write_bytes(dst.read_bytes().rstrip())
    with pytest.raises(ValueError):
        studies.review(dst, calls["day"], exits["trades"])
    with pytest.raises(ValueError):
        studies.review(journal(tmp_path, r[:-1]), calls["day"], exits["trades"])


def test_segmented_cannot_count_as_whole_trade(tmp_path, calls):
    e = node("exit253.cjs", "--json", "--segmented")
    r = observations(calls, e)
    result = studies.review(journal(tmp_path, r), calls["day"], e["trades"])
    counts = Counter(result["exits"])
    assert counts["segmented"] == counts["segmentBetter"] == 1
    assert counts["matched"] == counts["lossAvoided"] == counts["deltaPaise"] == 0
    next(x for x in r if x["kind"]=="protect_end")["segmented"] = False
    with pytest.raises(ValueError):
        studies.review(journal(tmp_path, r), calls["day"], e["trades"])


def test_real_observer_coexists_with_existing_books():
    results = node("session253.cjs")
    assert results["damagedWithheld"] and results["allEightClosed"]
    assert results["runs"][0]["matched"] == 1
    assert [x["unknown"] for x in results["runs"][:3]] == [0, 1, 1]


def probe(i, pct=1):
    return dict(id=str(i), pct=pct, controlPct=0, overlap=False, verdict="win" if pct>0 else "loss")


def test_outlier_and_absent_matches_cannot_pass():
    a = [probe(i) for i in range(30)]
    assert studies._assess(a, False)["status"] == "Eligible for a separate account test"
    assert studies._assess(a[:29], False)["status"] == "Collecting"
    assert "Inconclusive" in studies._assess(a, True)["status"]
    a[0]["controlPct"] = None
    assert "Inconclusive" in studies._assess(a, False)["status"]
    b = [probe(i,-1) for i in range(29)]+[probe(29, 40)]
    verdict = studies._assess(b, False)
    assert verdict["meanPct"] > 0 > verdict["trimmedPct"]
    assert verdict["status"] == "No entry advantage"


def test_freeze_first_thirty_before_outcomes_and_coverage_gate(tmp_path, monkeypatch):
    report = dict(trial=False, clean=True, proof=None, method="a"*24, cash=100000, settings={"start":100000}, build="v",
                  signals=[probe(0)], exits={}, counts=dict(breaches=1,recoveries=1,signals=1),
                  refused={}, states={}, minutes=1)
    monkeypatch.setattr(studies, "review", lambda *args: report)
    def day(d, old, marks=2):
        snapshot = dict(day=d, mark="a", accounts=dict(conductor=dict(valid=True,trades=0)),
                        opportunity234=dict(starts=1, due=2, measured=marks, continuous=True, build="v", paired_horizons=marks//2,
                        settings=report["settings"], patterns=dict(turn=dict(marks_60=1,marks_180=marks-1))))
        evidence = {}
        studies.close_studies(tmp_path, snapshot, [], old, evidence)
        assert not evidence.get("issues")
        return snapshot
    warm = day("2027-01-04", {}, 1)
    assert warm["study253"]["proof"] is None
    armed = day("2027-01-05", warm)
    assert armed["study253"]["proof"] == "2027-01-05" and not armed["study253"]["first30"]
    report.update(trial=True,proof="2027-01-05",signals=[probe(i) for i in range(32)])
    report["signals"][3].update(verdict="unknown", pct=None)
    full = day("2027-01-06", armed)
    assert full["study253"]["first30"][-1]["id"] == "29"
    assert "Inconclusive" in full["study253"]["summary"]["status"]
    report["signals"] = [probe(500)]
    assert day("2027-01-07", full)["study253"]["first30"] == full["study253"]["first30"]


@pytest.mark.parametrize("fault", ["gap", "missing", "account", "unmarked", "restart"])
def test_skip_only_interrupted_study_day(tmp_path, monkeypatch, fault):
    proof = "2027-01-04"
    frozen = [probe(i) for i in range(29)]
    prior = dict(proof=proof, first30=frozen, cash=100000, method="a"*24, mark="v")
    report = dict(trial=True, proof=proof, clean=fault != "gap", method=prior["method"], cash=100000,
                  signals=[probe(111)], exits={}, counts=dict(breaches=1,recoveries=1,signals=1),
                  refused={}, states={}, minutes=1)
    def review(*args):
        if fault in ("missing", "restart"):
            raise FileNotFoundError if fault == "missing" else ValueError
        return report
    monkeypatch.setattr(studies, "review", review)
    def day(d, previous):
        snapshot = dict(day=d, mark=None if fault == "unmarked" else "v",
                        accounts=dict(conductor=dict(valid=fault != "account", trades=0)))
        evidence = {}
        studies.close_studies(tmp_path, snapshot, [], previous, evidence)
        return snapshot, evidence
    skipped, evidence = day("2027-01-05", {"study253":prior, "mark":"v"})
    first = skipped["study253"]
    assert evidence["issues"] and first["first30"] == frozen and not first["interrupted"]
    assert first["excluded"] and first["excludedDays"] == 1
    fault = None
    report.update(clean=True, signals=[dict(probe(222), verdict="unknown", pct=None), probe(333)])
    later, evidence = day("2027-01-06", skipped)
    last = later["study253"]
    assert not evidence.get("issues") and not last["excluded"] and last["excludedDays"] == 1
    assert not last["interrupted"] and last["first30"] == frozen + report["signals"][:1]
    assert "missing" in last["summary"]["status"]


@pytest.mark.parametrize("change", ["method", "mark", "cash", "proof"])
def test_changed_trial_identity_stays_blocked(tmp_path, monkeypatch, change):
    prior = dict(proof="2027-01-04", first30=[probe(1)], cash=100000, method="a"*24, mark="v")
    report = dict(trial=True, proof=prior["proof"], clean=True, method=prior["method"], cash=100000,
                  signals=[probe(2)], exits={}, counts=dict(breaches=1,recoveries=1,signals=1),
                  refused={}, states={}, minutes=1)
    snapshot = dict(day="2027-01-05", mark="w" if change=="mark" else "v",
                    accounts=dict(conductor=dict(valid=True, trades=0)))
    if change != "mark":
        report[change] = {"method":"b"*24,"cash":1,"proof":"2027-01-03"}[change]
    monkeypatch.setattr(studies, "review", lambda *args: report)
    evidence = {}
    studies.close_studies(tmp_path, snapshot, [], {"study253":prior}, evidence)
    s = snapshot["study253"]
    assert s["interrupted"] and s["first30"] == prior["first30"] and evidence["issues"]


def test_partial_calibration_cannot_arm_trial(tmp_path, monkeypatch):
    report = dict(trial=False, proof=None, clean=False, method="a"*24, cash=100000,
                  signals=[], exits={}, counts=dict(breaches=0,recoveries=0,signals=0), build="v",
                  settings={"start":100000}, refused={}, states={}, minutes=1)
    snapshot = dict(day="2027-01-05", mark="v", accounts=dict(conductor=dict(valid=True, trades=0)),
                    opportunity234=dict(starts=1, due=2, measured=2, build="v", paired_horizons=1,
                                        settings=report["settings"]))
    monkeypatch.setattr(studies, "review", lambda *args: report)
    studies.close_studies(tmp_path, snapshot, [], {}, {})
    assert snapshot["study253"]["proof"] is None


def test_calibration_seal_to_next_session(tmp_path, monkeypatch):
    """Verify the actual public/private handoff, with generated dated accounting inputs."""
    from datetime import datetime
    from apex.conductor import evolution as ev, evolution_round as cycle, evolution_accounts, evolution_evidence
    settings = dict(start=100000)
    accounts = {k:dict(valid=True, net_rs=0, trades=0, won=0, lost=0, full_depth_trades=0,
                       touch_legs=0, runners=0, max_drawdown_rs=0)
                for k in ["conductor", *cycle.rounds.ROUNDS[0]["challengers"]]}
    def analyze(*args, **kwargs):
        return dict(accounts=copy.deepcopy(accounts), _calibration_paths={"conductor":[]})
    monkeypatch.setattr(evolution_accounts, "analyze", analyze)
    def observed(*args):
        return {"detail":{"opportunity_study":dict(settings=settings, build="test", starts=1, due=4,
                                       measured=2, paired_horizons=1, continuous=False, full_session=False)}}
    monkeypatch.setattr(evolution_evidence, "analyze", observed)
    folder = tmp_path/"evidence"
    folder.mkdir()
    proof = None
    for day in ("2027-01-04", "2027-01-05"):
        cycle.capture_open(tmp_path, datetime.fromisoformat(day+"T09:01"))
        start, end = studies._time(day, "09:15"), studies._time(day, "15:45")
        rows = [dict(kind="start", v=1, day=day, seq=1, at=start, close="15:45", trial=bool(proof),
                    proof=proof, cash=100000, settings=settings, method="a"*24, build="test",
                    partial=False, policy=studies.POLICY),
                dict(kind="finish", v=1, day=day, seq=2, at=end, summary=dict(ended=True, day=day, at=end,
                    partial=False, minutes=0, broken=0, trial=bool(proof), exit=dict(opened=0,matched=0),
                    entry=dict(counts=dict(breaches=0, recoveries=0, signals=0, matched=0, controls=0),
                               waiting=0, refused={})))]
        journal(folder, rows).rename(folder/("decisions-"+day+".jsonl"))
        card = dict(day=day, today=[dict(a,account=k,true_fill=True,has_journal=True) for k,a in accounts.items()])
        ev.publish(tmp_path, card)
        view = cycle.read(cycle.folder(tmp_path)/"latest.json")
        assert view["studyGate"]["proof"] == "2027-01-04", view["issues"]
        assert view["studyGate"]["enrolled"] == 0
        assert view["round"]["eligible_days"] == (2 if proof else 1)
        assert any(i["label"]=="Failed breaks · today" for i in view["metrics"])
        assert "first30" not in view and "decisions253" not in view
        sealed = cycle.read(cycle.folder(tmp_path)/"reviews"/(day+".json"))
        assert sealed["evidence"]["decisions253"]["trial"] == bool(proof)
        proof = view["studyGate"]["proof"]
    # The same session may never be silently excluded or reinstated on review.
    path = folder/("decisions-"+day+".jsonl")
    rows[-1]["summary"]["broken"] = 1
    journal(folder, rows).replace(path)
    with pytest.raises(ValueError, match="sealed entry study"):
        ev.publish(tmp_path, card)
    day = "2027-01-06"
    cycle.capture_open(tmp_path, datetime.fromisoformat(day+"T09:01"))
    path = folder/("decisions-"+day+".jsonl")
    card["day"] = day
    for row, clock in zip(rows, ("09:15","15:45")):
        row.update(day=day, at=studies._time(day, clock))
    rows[-1]["summary"].update(day=day, at=rows[-1]["at"])
    journal(folder, rows).replace(path)
    ev.publish(tmp_path, card)
    assert cycle.read(cycle.folder(tmp_path)/"days"/(day+".json"))["study253"]["excluded"]
    rows[-1]["summary"]["broken"] = 0
    journal(folder, rows).replace(path)
    with pytest.raises(ValueError, match="sealed entry study"):
        ev.publish(tmp_path, card)
