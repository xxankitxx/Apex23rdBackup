"""Synthetic records only. Never open market files or launch a study."""
from datetime import datetime
import json
import pickle
import runpy
import sys

import pytest

from research.fewest30dec import count as C
from research.fewest30dec.opening import BASE, RESTRICTED, correct_opening


DAY = "2026-12-08"
ENTRY = datetime.fromisoformat(DAY + "T10:22:01+05:30").timestamp()
ORB = dict(day=DAY, a=4921, z=4950, cost=-1.4, strike=25100, rr="PE", reason="STOP")
R2, R3, R5 = RESTRICTED


def observed(**changes):
    return dict(dict(trigger_t=ENTRY - .8, t_in=ENTRY - .6, t_out=ENTRY + 90, strike=25100, rr="PE",
                     weather_trig=dict(breadth_dir=.7, er60=.45, dir60=1, expiry_day=False, mins_open=67,
                                       regime="TREND", option_price=310)), **changes)


def correct(*source, row=ORB):
    # A later same-side variant in the journal cannot authorize an earlier buy.
    journal = {BASE: list(source), R2: [], R3: [observed(t_in=ENTRY + 15)], R5: []}
    return correct_opening(DAY, journal, [row], C.COST)


@pytest.mark.parametrize("source", [
    (), (observed(t_in=ENTRY + 1, trigger_t=ENTRY + .25),), (observed(t_in=ENTRY),),
    (observed(trigger_t=ENTRY - 2),), (observed(rr="CE"),), (observed(strike=25150),),
    (observed(), observed()), (observed(trigger_t=None),), (observed(trigger_t=ENTRY - .1),),
])
def test_no_weather_borrowed_from_a_different_break_or_a_later_fill(source):
    result = correct(*source)
    assert R2 not in result and R3 not in result
    assert result[BASE][0]["weather_trig"] is None
    assert result[R5][0]["t_in"] == ENTRY


def test_current_weather_only_and_original_price_paid_exactly_once():
    row = correct(observed(t_out=ENTRY + 900, ret_pct=999))
    assert row[R3] == row[R2] == row[BASE]
    r = row[R3][0]
    assert r["strike"] == ORB["strike"] and r["t_out"] == ENTRY + 29
    assert r["ret_pct"] - C.COST == pytest.approx(-1.4)
    assert r["weather_trig"]["breadth_dir"] == .7 and "option_price" not in r["weather_trig"]
    wrong = correct(observed(expiry="2026-12-15"), row=dict(ORB, expiry=DAY))
    assert R3 not in wrong


def test_veto_unknown_and_unrestricted_are_separate():
    row = correct(observed(weather_trig=dict(breadth_dir=.5999, expiry_day=True)))
    assert row[R3] == [] and row[R2] == row[BASE]
    row = correct(observed(weather_trig=dict(breadth_dir=.60, expiry_day=False, mins_open=55)))
    assert row[R2] == [] and row[R3] == row[BASE]
    row = correct(observed(weather_trig=dict(breadth_dir=float("nan"), expiry_day=True)))
    assert R3 not in row
    assert R3 not in correct_opening(DAY, {BASE: [observed()]}, [ORB], C.COST)
    journal = {BASE: [observed()], R3: []}
    assert correct_opening("2026-12-28", journal, [ORB], C.COST) is journal


def test_trigger_time_drives_r005_and_no_partial_study_when_second_break_unknown():
    assert correct(row=dict(ORB, a=19800, z=19840))[R5]  # signal 14:29:59
    assert correct(row=dict(ORB, a=19801, z=19840))[R5] == []
    two = correct_opening(DAY, {BASE: [observed()], R3: []},
                          [ORB, dict(ORB, rr="CE", a=5001, z=5010)], C.COST)
    assert len(two[BASE]) == 2 and R3 not in two


def test_identical_training_results_after_all_later_records_change():
    # 12 trades each, disjoint except for an intentionally weaker clone.
    early = {b: {d: [(t, t + 1, x, 24400, "PE")] for d in range(12)}
             for b, t, x in (("first", 10, .5), ("copy", 10, -.5), ("second", 30, -.5), ("third", 50, .4))}
    expected = C.freeze(early, range(12))
    assert len(expected["every group"]) == 4
    assert not any("copy" in g for g, _ in expected["every group"])
    later = {b: dict(v) for b, v in reversed(early.items())}
    later["later_only"] = {12: [(1, 2, 999, 24700, "CE")]}
    later["first"][12] = [(10, 11, -99, 24800, "CE")]
    later["copy"][12] = [(10, 11, 999, 24800, "PE")]
    later["third"][12] = []
    assert C.freeze(later, range(12)) == expected
    assert C.measure(later, ("third", "second"), [12]) is None
    assert C.measure(later, ("third",), [12]) == {}
    assert C.measure(later, ("first",), [12])["lost"] == 1


def test_tie_priority_does_not_depend_on_sale_price_or_sale_time():
    X = {"a": {0: [(10, 20, -5), (10, 15, 6)]}, "b": {0: [(10, 11, 7), (20, 21, 3)]}}
    assert C.walk(X, ("a", "b"), [0]) == {0: [-5]}
    assert C.walk(X, ("b", "a"), [0]) == {0: [7, 3]}


def test_frozen_calendar_and_cross_year_followup():
    dates = [*C.STUDY, "2026-12-31", "2027-01-01"]
    assert C.halves(dates) == (list(range(15)), list(range(15, 30)))
    with pytest.raises(ValueError):
        C.halves(dates[:2] + dates[3:])
    dates[3] = "2026-11-21"
    with pytest.raises(ValueError):
        C.halves(dates)


def test_loader_rejects_cross_day_exit_and_unknown_results(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "ROOT", tmp_path)
    monkeypatch.setattr(C, "PAPER", tmp_path)
    cache = tmp_path / "research/loss30/orb_right.pkl"
    cache.parent.mkdir(parents=True)
    cache.write_bytes(pickle.dumps([ORB]))
    dataset = {BASE: [observed()], R3: [], "late": [observed(ret_pct=99, t_out=ENTRY + 86400)],
               "unresolved": [observed(ret_pct=None)], "empty": []}
    (tmp_path / f"{DAY}.json").write_text(json.dumps({"books": {k: {"trades": v} for k, v in dataset.items()}}))
    x = C.load([DAY])
    assert set(x) == {BASE, R3, "empty"}
    assert x[R3][0][0][2] == pytest.approx(ORB["cost"])


def test_report_keeps_frozen_denominators_when_one_book_disappears(capsys):
    x = {b: {d: [(t, t + 1, 1, 24400, "PE")] for d in range(15)}
         for b, t in (("a", 10), ("b", 30), ("c", 50))}
    for b in ("a", "b"):
        x[b].update({d: [] for d in range(15, 32)})
    for b in x:
        x[b][30] = x[b][31] = [(1, 2, 1, 24400, "PE")]
    C.report_split(x, [*C.STUDY, "2026-12-31", "2027-01-01"])
    output = capsys.readouterr().out
    assert "20 picked for fewest losses selected 4" in output
    assert "second half missing 3 inactive 1 in profit 0 among 0 active" in output
    assert "additional missing 0 inactive 0 in profit 4 among 4 active" in output


def test_condition_study_uses_same_trigger_guard_and_date_limit(tmp_path, monkeypatch):
    # Redirect the legacy import-time loader to a completely synthetic directory.
    monkeypatch.setattr(sys, "path", sys.path.copy())
    script = C.ROOT / "research/fewest30dec/conditions.py"
    cache = tmp_path / "research/loss30/orb_right.pkl"
    cache.parent.mkdir(parents=True)
    cache.write_bytes(pickle.dumps([ORB]))
    saved = tmp_path / "research/conductors13dec/trades_full.pkl"
    saved.parent.mkdir(parents=True)
    saved.write_bytes(pickle.dumps({"2026-11-27": {"src": "replay", "books": {}}}))
    paper = tmp_path / "data/paper"
    paper.mkdir(parents=True)
    bad = [observed(trigger_t=ENTRY + 59, t_in=ENTRY + 60)]
    (paper / f"{DAY}.json").write_text(json.dumps({BASE: {"trades": bad}, R3: {"trades": bad}}))
    (paper / "2026-12-31.json").write_text("outside study")
    local = tmp_path / "research/fewest30dec/conditions.py"
    local.parent.mkdir(parents=True)
    local.write_bytes(script.read_bytes())
    scope = runpy.run_path(str(local))
    day = scope["D"][DAY]
    assert day[BASE][0]["weather_trig"] is None and R3 not in day
    assert "2026-12-31" not in scope["D"]
