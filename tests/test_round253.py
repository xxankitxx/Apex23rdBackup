"""Prospective comparison schedule. Generated daily totals only, in temporary folders."""
from copy import deepcopy
from datetime import date, datetime

import pytest

from apex import config
from apex.conductor import evolution as ev, evolution_accounts, evolution_round as er, rounds, scorecard


def account(net):
    return dict(valid=True, net_rs=net, trades=1, won=int(net > 0), lost=int(net < 0),
                full_depth_trades=1, touch_legs=0, runners=0, max_drawdown_rs=max(0, -net))


def session(day, mark="same"):
    return dict(day=day, schema=1, mark=mark, issues=[], review_policy_id=er.review_policy_id(),
                accounts={"conductor": account(100), "conductor_pp": account(1500)})


def seal(base, record):
    path = base / "days" / (record["day"] + ".json")
    er.write(path, dict(record, digest=er._digest(record)))
    return path


def test_fixed_boundary_and_no_repetition_or_mid_round_promotion():
    saved = deepcopy(rounds.ROUNDS)
    old, first = er.window("2027-01-03")
    assert first == ["2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01"]
    assert old["sessions"] == 20
    new, dates = er.window("2027-01-04")
    assert dates == ["2027-01-04"] and new["name"] == "Round 2"
    assert new["fresh_after"] == first[-1] and "interrupted_after" not in new
    assert rounds.shown(dates[0]) == new
    for key in ("sessions", "live", "challengers"):
        assert new[key] == old[key]
    assert new["live"] == "conductor" and len(new["challengers"]) == 5
    assert rounds.clean_days(new) == 15 and rounds.MIN_DIFFERENT == 8 and len(rounds.TESTS) == 6
    second, ds = er.window("2027-02-01")
    third, more = er.window("2027-03-01")
    assert second == new and len(ds) == len(more) == 20 and "2027-01-26" not in ds
    assert more[0] == "2027-02-02" and not set(ds).intersection(more)
    assert third["continuation"] and "fresh_after" not in third
    assert rounds.shown("2027-03-02")["name"] == "Round 4"
    assert rounds.ROUNDS == saved


def test_holiday_defers_start_and_registration_waits_for_full_boundary():
    holiday = lambda d: d != date(2027, 1, 4) and config.is_trading_day(d)
    old = deepcopy(rounds.ROUNDS[0])
    proposed = dict(old, name="Next", challengers=["other"], **{"from":"2027-01-03"})
    reg = [old, proposed]
    assert er.window("2027-01-04", reg, holiday)[0]["name"] == "Round 1"
    new, days = er.window("2027-01-05", reg, holiday)
    assert days == ["2027-01-05"] and new["challengers"] == old["challengers"]
    assert "2027-02-03" in er.register_notes("2027-01-05", reg, holiday)[0]
    assert er.window("2027-02-02", reg, holiday)[0]["name"] == "Round 2"
    next_spec, ds = er.window("2027-02-04", reg, holiday)
    assert next_spec["name"] == "Next" and ds == ["2027-02-03", "2027-02-04"]


def test_sealed_gap_and_drift_stay_in_old_dates_and_cannot_confirm(tmp_path):
    old, dates = er.window("2027-01-01")
    history = {d: session(d, "old" if i == 0 else "different") for i, d in enumerate(dates)}
    history[dates[0]]["accounts"]["conductor"]["coverage_issues"] = ["Journal gap"]
    before = er.assess(old, dates, history)
    assert before["eligible_dates"] == dates[1:] and before["rules_changed"] == []
    assert before["mark"] == "different" and before["issues"] == [dates[0] + " · Journal gap"]
    assert not before["over"] and not before["passed"]
    base = er.folder(tmp_path)
    unchanged = {}
    for row in history.values():
        path = seal(base, row)
        unchanged[path] = path.read_bytes()
    new, slots = er.window("2027-02-01")
    records = {d: session(d) for d in slots}
    report = er.assess(new, slots, {**history, **records})
    assert report["passed"] == ["conductor_pp"] and report["eligible_days"] == 20
    assert report["eligible_dates"] == slots and report["policy_id"] == "same"
    ev._finish_missed_windows(base, new)
    assert not (base / "closed").exists()
    archive = ev._history(base, slots[0])
    assert len(archive) == 1 and "Interrupted" in archive[0]["decision"]
    assert "4 local seals" in archive[0]["decision"] and archive[0]["to"] == dates[-1]
    er.write(base / "closed" / (dates[-1]+".json"), dict(report, last_day=dates[-1]))
    ev._confirm(base, new, report)
    assert not report["confirmed"]
    assert all(p.read_bytes() == content for p, content in unchanged.items())
    assert not er.rebaselines(tmp_path)


@pytest.mark.parametrize("defect", ["missing", "invalid", "unpriced", "gap"])
def test_only_a_covered_lead_can_set_the_rule_version(defect):
    spec, dates = er.window("2027-02-01")
    assert len(dates) == 20
    rows = {d: session(d, "B") for d in dates}
    first = rows[dates[0]]
    first["mark"] = "A"
    lead = first["accounts"][spec["live"]]
    if defect == "missing":
        del first["accounts"][spec["live"]]
    elif defect == "invalid":
        lead.update(valid=False, reasons=["Broken journal"])
    elif defect == "unpriced":
        lead.update(net_rs=None)
    else:
        lead.update(coverage_issues=["Journal gap 631.5s"])
    opening = er.assess(spec, dates[:1], rows)
    assert opening["mark"] is None and opening["policy_id"] is None
    report = er.assess(spec, dates, rows)
    assert report["done"] == 20 and report["eligible_days"] == 19
    assert report["eligible_dates"] == dates[1:] and report["dropped_days"] == 1
    assert report["policy_id"] == "B" and report["rules_changed"] == []
    assert report["issues"] == opening["issues"] and len(opening["issues"]) == 1
    assert report["live_net_rs"] == 1900


def test_uncovered_lead_cannot_move_an_existing_baseline():
    spec, dates = er.window("2027-02-01")
    rows = {d: session(d) for d in dates}
    rows[dates[1]].update(mark="uncovered", rebaseline="manual")
    rows[dates[1]]["accounts"][spec["live"]]["coverage_issues"] = ["Broken close"]
    rows[dates[2]].update(mark="new")
    report = er.assess(spec, dates, rows)
    assert report["policy_id"] == "same" and not report["rebaselined"]
    # The recorded change remains visible even though its broken lead
    # prevents the requested rebaseline from taking effect.
    assert report["rules_changed"] == dates[1:3]
    assert report["eligible_dates"] == dates[:1] + dates[3:]


@pytest.mark.parametrize("changed", [False, True])
def test_two_fresh_full_windows_needed_for_confirmation(tmp_path, changed):
    base = er.folder(tmp_path)
    spec, slots = er.window("2027-02-01")
    rows = {d: session(d) for d in slots}
    for rec in rows.values():
        seal(base, rec)
    second, later = er.window("2027-03-01")
    ev._finish_missed_windows(base, second)
    assert er.read(base / "closed" / "2027-02-01.json")["passed"] == ["conductor_pp"]
    repeat = er.assess(second, later, {d: session(d, "different" if changed else "same") for d in later})
    ev._confirm(base, second, repeat)
    assert repeat["confirmed"] == ([] if changed else ["conductor_pp"])


@pytest.mark.parametrize("missing", [5, 6])
def test_no_loss_reset_after_fresh_start_and_absences_consume_slots(missing):
    spec, slots = er.window("2027-02-01")
    rows = {d: session(d) for d in slots[missing:]}
    rows[slots[missing]]["accounts"]["conductor"] = account(-5000)
    report = er.assess(spec, slots, rows)
    assert report["done"] == 20 and report["eligible_days"] == 20-missing
    assert report["live_losing_days"] == 1 and report["live_net_rs"] == -5000+100*(19-missing)
    assert report["passed"] == (["conductor_pp"] if missing == 5 else [])
    for d in slots[missing+1:]:
        rows[d]["mark"] = "changed"
    blocked = er.assess(spec, slots, rows)
    assert blocked["eligible_days"] == 1 and blocked["live_net_rs"] == -5000
    assert not blocked["passed"] and blocked["rules_changed"] == slots[missing+1:]
    assert er.window("2027-02-02")[1] == ["2027-02-02"]


def test_launch_interim_seal_review_reopen_and_public_dashboard(tmp_path, monkeypatch):
    # Real launch/version code and nightly projection, generated reconciled account inputs.
    day = "2027-01-04"
    base = er.folder(tmp_path)
    assert er.capture_open(tmp_path, datetime(2027, 1, 3, 8)) is None
    assert not base.exists()
    identity = er.capture_open(tmp_path, datetime(2027, 1, 4, 8, 10))
    assert identity and er.capture_open(tmp_path, datetime(2027, 1, 4, 9, 20)) == identity
    stamp = er.read(base / "open" / (day+".json"))
    assert stamp["contract"]["from"] == day and stamp["contract"]["name"] == "Round 2"
    pending = scorecard.build(day, str(tmp_path))["round"]
    assert pending["review_pending"] and pending["done"] == 1 and pending["from"] == day
    spec = rounds.shown(day)
    accounts = {k: account(-200 if k == "conductor" else 1400) for k in [spec["live"], *spec["challengers"]]}
    def generated(*args, participants, **kwargs):
        assert participants == list(accounts)
        return dict(accounts=deepcopy(accounts))
    monkeypatch.setattr(evolution_accounts, "analyze", generated)
    card = dict(day=day, today=[dict(rec, account=a, true_fill=True, has_journal=True)
                               for a, rec in accounts.items()])
    report, _ = ev.publish(tmp_path, card)
    assert report["eligible_days"] == report["done"] == 1 and report["live_net_rs"] == -200
    assert report["clean_days_needed"] == 15 and not report["confirmed"]
    assert ev.saved_round(tmp_path, day) == report and not ev.missed_days(tmp_path, day)
    v = er.read(base / "latest.json")
    assert v["round"]["fresh_after"] == "2027-01-01"
    assert v["round"]["scheduled_days"] == v["round"]["eligible_dates"] == [day]
    assert "Interrupted" in v["round"]["history"][0]["decision"]
    assert all("ahead_rs" not in row and "net_rs" not in row for row in v["round"]["rows"])
    assert not (base / "closed").exists()


@pytest.mark.parametrize("problem", ["drift", "peer"])
def test_no_result_leak_when_coverage_is_already_unattainable(tmp_path, problem):
    spec, slots = er.window("2027-01-12")
    base = er.folder(tmp_path)
    rows = {d: session(d) for d in slots}
    for d in slots[1:]:
        if problem == "drift":
            rows[d]["mark"] = "new"
        else:
            rows[d]["accounts"]["conductor_pp"]["valid"] = False
    report = er.assess(spec, slots, rows)
    assert report["done"] == 7 and report["eligible_days"] == (1 if problem == "drift" else 7)
    last = rows[slots[-1]]
    last["live"] = ev._view(last["day"], last["accounts"]["conductor"])
    view = ev._dashboard(ev._project(base, {"day": last["day"]}, report, [last],
                                    {"accounts": last["accounts"]}, {}))
    assert "Too few" in view["issues"][0] and not view["round"]["passed"]
    if problem == "drift":
        assert view["round"]["rules_changed"] == slots[1:]
        assert any("No automatic reset" in note for note in view["issues"])
    else:
        assert report["rows"][0]["name"] in view["issues"][0]
    assert all("daily" not in row and "net_rs" not in row for row in view["round"]["rows"])


@pytest.mark.parametrize("edit", ["in_place", "new_module"])
def test_review_edit_does_not_seal_hybrid_and_fresh_attempt_can_complete(tmp_path, monkeypatch, edit):
    day = "2027-01-04"
    base = er.folder(tmp_path)
    module = tmp_path / "evolution_example.py"
    module.write_text("v=1")
    monkeypatch.setattr(ev, "_review_sources", lambda: sorted(tmp_path.glob("evolution*.py")))

    def generated(*args, **kwargs):
        if edit == "new_module":
            (tmp_path / "evolution_added.py").write_text("v=2")
        else:
            module.write_text("v=2")
        return dict(schema=1, day=day, issues=["No launch"], accounts={}, live={"valid": False}), {}, {}

    monkeypatch.setattr(ev, "_daily", generated)
    with pytest.raises(ValueError, match="Review sources changed"):
        ev.publish(tmp_path, {"day": day})
    assert not (base / "days" / (day + ".json")).exists()
    assert not (base / "reviews" / (day + ".json")).exists() and not (base / "latest.json").exists()
    result, _ = ev.publish(tmp_path, {"day": day})
    assert result["done"] == 1 and result["eligible_days"] == 0
    assert ev._summary(base, day)["review_version"] == ev._review_version()
