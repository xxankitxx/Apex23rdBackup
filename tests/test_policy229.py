"""Read-only source inputs. Every generated file is under pytest's temporary tree."""
from datetime import datetime
import json
from types import SimpleNamespace

import pytest
import run_apex
from apex import config
from apex.conductor import evolution as ev, evolution_round as er, scorecard


DAY = "2026-12-29"


@pytest.fixture(autouse=True)
def only_temp_outputs(tmp_path, monkeypatch):
    monkeypatch.setenv("APEX_DATA", str(tmp_path))
    monkeypatch.setattr(scorecard, "default_data_dir", lambda: str(tmp_path))


def series(lead=4000, touch=(), bases=None):
    # Preserve the original uninterrupted Dec 29–Jan 25 calendar used in this fixture.
    saved = {k: v for k, v in er.rounds.ROUNDS[0].items() if k != "interrupted_after"}
    spec, dates = er.window("2027-01-25", [saved])
    values = bases or [500 * i - 9000 for i in range(20)]
    rows = {}
    for i, (d, amount) in enumerate(zip(dates,values)):
        def side(net):
            return dict(valid=True,net_rs=net,trades=1,touch_legs=int(i in touch),
                        full_depth_trades=int(i not in touch),
                        touch_notional_rs=90000 if i in touch else 0)
        rows[d] = dict(day=d,mark="v",accounts={"conductor":side(amount),"conductor_pp":side(amount+lead)})
    return spec, dates, rows


def test_materiality_uses_reference_only_and_cannot_hide_large_loss():
    spec, days, records = series(8000)
    pivot = records[days[0]]["accounts"]["conductor_pp"]
    pivot["net_rs"] = -9000.01
    first = er.assess(spec, days, records)["rows"][0]
    assert first["passed"] and not first["guard_notes"] and first["worst_excess_rs"] == .01
    assert first["worst_tolerance_rs"] == 250
    pivot["net_rs"] = -30000
    second = er.assess(spec, days, records)["rows"][0]
    assert second["worst_tolerance_rs"] == first["worst_tolerance_rs"]
    assert any("Worst matched loss" in s for s in second["guard_notes"])
    assert er._loss_tolerance([{"net_rs":500}]*20, er.review_policy()) == 10
    assert er._loss_tolerance([{"net_rs":-500000},{"net_rs":500000}], er.review_policy()) == 1000


def test_no_depth_proof_and_zero_differences_are_not_execution_support():
    spec, days, records = series(10000, range(20))
    r = er.assess(spec,days,records)
    a = r["rows"][0]
    assert a["passed"] and a["depth_days"] == 0 and a["execution_unverified"]
    assert any("No matched day" in s for s in a["guard_notes"])
    assert a["status"] == "Candidate · review concerns"
    for side in records[days[0]]["accounts"].values():
        side.update(trades=0,net_rs=0,touch_legs=0,touch_notional_rs=0)
    a = er.assess(spec,days,records)["rows"][0]
    assert a["guard_notes"] and a["depth_days"] == 1 and a["depth_ahead_rs"] == 0
    for d in days[1:]:
        row = records[d]["accounts"]["conductor_pp"]
        row["net_rs"] = records[d]["accounts"]["conductor"]["net_rs"]
    assert er.assess(spec,days,records)["rows"][0]["status"] == "Too few different days"


@pytest.mark.parametrize("proof", ["touch", "missing", "depth"])
def test_only_depth_supported_repeat_can_confirm(tmp_path, proof, monkeypatch):
    monkeypatch.delitem(er.rounds.ROUNDS[0], "interrupted_after")
    spec, days, records = series(10000, range(20) if proof == "touch" else ())
    base = er.folder(tmp_path)
    for d, row in records.items():
        if proof == "missing":
            row["accounts"]["conductor_pp"].pop("full_depth_trades")
        row["schema"] = 1
        er.write(base/"days"/(d+".json"),dict(row,digest=er._digest(row)))
    prior = er.assess(spec,days,records)
    assert prior["passed"] == ["conductor_pp"]
    er.write(base/"closed"/(days[-1]+".json"),prior)
    second, dates = er.window("2027-02-23")
    assert len(dates) == 20 and second["from"] == "2027-01-27"
    clean = series(10000)[2]
    later = er.assess(second,dates,{d: dict(row,day=d) for d,row in zip(dates, clean.values())})
    assert later["passed"] == prior["passed"] and not later["rows"][0]["guard_notes"]
    ev._confirm(base,second,later)
    assert later["confirmed"] == (["conductor_pp"] if proof == "depth" else [])


@pytest.mark.parametrize("clean,amount,flag", [
    (1, .01, "Only 1 differing"), (7, 5000, "Only 7 differing"),
    (8, 9.99, "Average lead below"), (8, 10, None)])
def test_depth_only_lead_requires_independent_days_and_materiality(clean, amount, flag):
    spec, days, records = series(10000, range(20-clean))
    for d in days[-clean:]:
        accounts = records[d]["accounts"]
        accounts["conductor_pp"]["net_rs"] = accounts["conductor"]["net_rs"] + amount
    row = er.assess(spec,days,records)["rows"][0]
    assert row["passed"] and len(row["tests"]) == 6 and row["depth_different"] == clean
    if flag:
        assert any(flag in note for note in row["guard_notes"])
    else:
        assert not row["guard_notes"]


def test_symmetric_price_sensitivity_and_distinct_review_policy(monkeypatch):
    spec, days, records = series(10000, range(20))
    records[days[0]]["accounts"]["conductor_pp"]["touch_notional_rs"] = 100000
    r = er.assess(spec,days,records)
    a = r["rows"][0]
    assert a["matched_live_estimated_pct"] == 50 == a["estimated_pct"]
    assert [v["ahead_rs"] for v in a["stress_table"]] == [199975, 199900, 199700]
    assert a["stressed_ahead_rs"] == 199975
    lines = "\n".join(scorecard._round_lines(r))
    assert "confirmation gate" in lines and "300 bp" in lines and "unknown" in lines
    monkeypatch.setattr(er,"review_policy",lambda:dict(r["review_policy"],worst_floor_rs=12))
    other = er.assess(spec,days,records)
    assert other["policy_id"] == r["policy_id"] and other["review_policy_id"] != r["review_policy_id"]
    records[days[0]]["review_policy_id"] = r["review_policy_id"]
    incompatible = er.assess(spec,days,records)
    assert incompatible["eligible_days"] == 19 and "safeguards" in incompatible["issues"][0]


@pytest.mark.parametrize("name",["apex/config.py","apex/engine/engine.py","apex/greeks.py","apex/predict/helper.py"])
def test_python_comment_change_preserves_comparison_mark(tmp_path,name):
    target = tmp_path / name
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(b"A = 1\n")
    spec = er.window(DAY)[0]
    a = er.manifest(spec,tmp_path)
    target.write_bytes(b"# new explanation\r\nA=1   # changed comment\r\n")
    assert er.manifest(spec,tmp_path) == a
    target.write_bytes(b"A = 2\n")
    assert er.manifest(spec,tmp_path)["mark"] != a["mark"]


def test_start_witness_skips_ast_and_preserves_engine_env(tmp_path,monkeypatch):
    monkeypatch.delenv("APEX_SUMMIT_LIVE",raising=False)
    for key in ("APEX_SUMMIT_FEATURES","APEX_SUMMIT_COMPARISON"):
        monkeypatch.delenv(key,raising=False)
    now = datetime(2026,12,29,9,12)
    with monkeypatch.context() as ctx:
        ctx.setattr(er.ast,"parse",lambda *a,**k:pytest.fail("No AST work before feed"))
        run_apex._stamp_live_policy(str(tmp_path),now)
    stamp = er.read(er.folder(tmp_path)/"open"/(DAY+".json"))
    expected = run_apex.child_env("live",str(tmp_path))
    assert stamp["overrides"] == er._overrides(expected) != er._overrides()
    assert stamp["witness"] == "bytes-v1"
    def verify_child(cmd,**kw):
        assert kw["env"] == expected
        return SimpleNamespace(stdout="ledger saved", returncode=0)
    run_apex.scorecard_after_close(str(tmp_path),verify_child,day=DAY)


def test_preopen_fix_replaces_provisional_build_but_not_after_first_market_minute(tmp_path,monkeypatch):
    spec = er.window(DAY)[0]
    file = er.folder(tmp_path)/"open"/(DAY+".json")
    er.capture_open(tmp_path,datetime(2026,12,29,8,10))
    first = er.read(file)
    monkeypatch.setenv("APEX_POOL_ASOF","2026-12-27")
    er.capture_open(tmp_path,datetime(2026,12,29,9,14))
    second = er.read(file)
    assert second["mark"] != first["mark"]
    assert second["pre_open_history"][0]["digest"] == first["digest"]
    assert not er.verify_open(tmp_path,spec,DAY)[1]
    monkeypatch.setenv("APEX_POOL_ASOF","2026-12-28")
    er.capture_open(tmp_path,datetime(2026,12,29,9,15))
    assert er.read(file)["changed_on_restart"]
    assert er.verify_open(tmp_path,spec,DAY,late=True)[1]


def test_no_changed_late_source_can_be_silently_certified(tmp_path,monkeypatch):
    pool = tmp_path/"pool.json"
    pool.write_text("{}")
    monkeypatch.setenv("APEX_POOL_FILE",str(pool))
    er.capture_open(tmp_path,datetime(2026,12,29,8))
    pool.write_text('{"new":1}')
    mark, notes = er.verify_open(tmp_path,er.window(DAY)[0],DAY,late=True)
    assert not mark and notes


def test_overnight_roll_once_only_before_open(tmp_path,monkeypatch):
    stamps = []
    monkeypatch.setattr(run_apex,"_stamp_live_policy",lambda data,when,*,inherited:stamps.append((when.date(),inherited)))
    yesterday = datetime(2026,12,28,16).date()
    for dt in (datetime(2026,12,29,7),datetime(2026,12,29,10),datetime(2026,12,30,10)):
        yesterday = run_apex._roll_policy(config,tmp_path,yesterday,dt,"initial")
    assert stamps == [(datetime(2026,12,29,7).date(),"initial")]
    assert run_apex._review_near_open(config,datetime(2026,12,29,9,14))
    assert not run_apex._review_near_open(config,datetime(2026,12,29,8,14))


def test_overnight_cannot_certify_different_inputs(tmp_path,monkeypatch,capsys):
    when = datetime(2026,12,28,16)
    monkeypatch.setattr(er,"_session_inputs",lambda d: {"forecast":"yesterday"})
    identity = run_apex._stamp_live_policy(str(tmp_path),when)
    folder = er.folder(tmp_path)/"open"
    assert identity and not (folder/"2026-12-28.json").exists()
    run_apex._roll_policy(config,str(tmp_path),when.date(),datetime(2026,12,29,8),identity)
    assert (folder/(DAY+".json")).exists()
    monkeypatch.setattr(er,"_session_inputs",lambda d: {"forecast":"changed"})
    run_apex._roll_policy(config,str(tmp_path),when.date(),datetime(2026,12,30,8),identity)
    assert not (folder/"2026-12-30.json").exists()
    assert "Cannot attest" in capsys.readouterr().out


def test_real_launcher_timeout_uses_own_exception_handler(tmp_path,monkeypatch,capsys):
    # A disposable reporting process, with a timeout too short to load a ledger.
    # No engine, broker, app or trading code, no mock of subprocess.run.
    monkeypatch.setattr(run_apex,"_REVIEW_TIMEOUT",.0001)
    run_apex.scorecard_after_close(str(tmp_path),day=DAY)
    assert "Session report timed out." in capsys.readouterr().out


def test_recover_older_dated_scorecard_after_current_one_is_safe(tmp_path,monkeypatch):
    second = "2026-12-30"
    monkeypatch.setattr(config,"now_ist",lambda:datetime(2026,12,30,16))
    monkeypatch.setattr(ev,"missed_days",lambda *a:[DAY])
    saved = []
    def observed(data,card,*,late=False,defer_close=False):
        saved.append((card["day"],late,defer_close))
        if late:
            first = json.loads((tmp_path/"conductor"/"scorecards"/f"scorecard_{second}.json").read_bytes())
            assert first["round"]["published"] and first["round"]["recovery_pending"]
            assert "withheld" in scorecard.render(first) and not first["round"]["passed"]
        return dict(card["round"],published=True,recovery_pending=False), {"live":{"valid":False},"issues":[]}
    monkeypatch.setattr(ev,"publish",observed)
    assert scorecard.main(["--data",str(tmp_path),second,"--after-close"]) == 0
    assert saved == [(second,False,True),(DAY,True,False),(second,False,False)]
    today = json.loads((tmp_path/"conductor"/"scorecards"/f"scorecard_{second}.json").read_bytes())
    assert not today["round"]["recovery_pending"]
    back = json.loads((tmp_path/"conductor"/"scorecards"/f"scorecard_{DAY}.json").read_bytes())
    assert back["round"]["published"] and not back.get("interim")
