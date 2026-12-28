"""Minute attribution with generated phase maps, an in-memory sink and a fake clock."""
import json
from datetime import datetime
from types import SimpleNamespace as NS

import pytest

from apex import engine_main as em


@pytest.fixture
def rig(monkeypatch):
    e = em.Engine.__new__(em.Engine)
    e.mode, e.day, e.guard = "live", "2026-12-22", NS()
    clock, records = NS(t=1.), []
    monkeypatch.setattr(em, "time", NS(perf_counter=lambda: clock.t, monotonic=lambda: clock.t))
    monkeypatch.setattr(em, "log", lambda *_: None)
    monkeypatch.setattr(em.paper, "save_status", lambda: {})
    monkeypatch.setattr(em, "_append_jsonl", lambda path, rec: records.append(json.loads(json.dumps(rec))))

    def tick(second, ph, ms=80.):
        e.now_dt = datetime(2026, 12, 22, 10, 0, second, 123000)
        e._ph = ph
        e._loop_stat(ms)

    return e, clock, records, tick


def test_live_rollover_same_call_and_idle_exclusion(rig):
    e, clock, records, tick = rig
    tick(1, {"step:greeks": .001, "step:one-hz": .0001, "step:pre-books": .001,
             "book:A": .030, "publish entry": .023, "step:books": .032, "publish": .040})
    tick(2, {"quant view": .020, "step:greeks": .001, "edge snapshot": .003,
             "avwap": .005, "step:one-hz": .010, "step:pre-books": .001,
             "conductor": .006, "save books (trade)": .004, "step:books": .014}, 60.)
    tick(3, {"edge snapshot": .006, "step:one-hz": .007})  # no book loop
    tick(4, {"edge snapshot": .011})  # interrupted before the lap closed
    assert not records
    clock.t = 60.
    tick(5, {"step:pre-books": .001, "save books (shadow)": .010, "step:books": .011})
    assert len(records) == 1
    row = records[0]
    assert row["n"] == 4 and row["ph"]["step:books"] == [11.5, 32.]
    assert "phase_calls" not in e.perf and row["publication"]["n"] == row["tail"]["over100"] == 0
    calls = row["phase_calls"]
    assert calls["one_hz"] == dict(n=2, p95_ms=10., p99_ms=10., max_ms=10.,
                                  worst=dict(mkt="10:00:02.123", tick_ms=60., top_phase="avwap", top_ms=5.))
    assert calls["run_books"]["n"] == 2 and calls["run_books"]["max_ms"] == 32.
    assert calls["run_books"]["worst"]["top_phase"] == "book:A"
    assert calls["run_books_without_save"]["n"] == calls["run_books_with_save"]["n"] == 1
    assert calls["run_books_with_save"]["max_ms"] == 14.
    assert calls["book_save"]["max_ms"] == 4.
    assert calls["book_save"]["worst"]["top_phase"] == "save books (trade)"
    tick(6, {"step:pre-books": .001, "save exit state": 0., "step:books": .012})
    clock.t = 120.
    tick(7, {})
    calls = records[1]["phase_calls"]
    assert calls["one_hz"] == dict(n=0, p95_ms=None, p99_ms=None, max_ms=None, worst=None)
    assert calls["run_books_without_save"]["n"] == 0
    assert calls["run_books_with_save"]["n"] == calls["book_save"]["n"] == 2
    assert calls["run_books_with_save"]["worst"]["mkt"] == "10:00:06.123"
    assert calls["book_save"]["worst"]["top_phase"] == "save books (shadow)"


def test_percentile_convention(rig):
    e, _, records, tick = rig
    for i in reversed(range(200)):
        tick(1, {"step:books": i / 10000})
    e._perf_minute(e._lp, True, True)
    stats = records[0]["phase_calls"]["run_books"]
    assert (stats["n"], stats["p95_ms"], stats["p99_ms"], stats["max_ms"]) == (200, 19., 19.8, 19.9)


def test_probe_faults_preserve_ordinary_record(rig, monkeypatch):
    e, _, records, tick = rig

    def fail(*_):
        raise RuntimeError("optional timing failure")

    monkeypatch.setattr(em._PhaseCalls, "add", fail)
    tick(1, {"step:books": .003})
    monkeypatch.setattr(em._PhaseCalls, "report", fail)
    e._perf_minute(e._lp, True, True)
    assert "phase_calls" not in records[0] and records[0]["ph"]["step:books"] == [3., 3.]
    assert e.perf["n"] == 1 and records[0]["publication"]["n"] == 0


def test_nonlive_profile_untouched(rig, monkeypatch):
    e, _, records, tick = rig
    e.mode = "sim"
    monkeypatch.setattr(em, "_PhaseCalls", lambda: pytest.fail("live only"))
    tick(1, {"step:books": .003})
    e._perf_minute(e._lp, False, True)
    assert "phase_calls" not in e._lp and "phase_calls" not in records[0]


def test_aligned_thread_cost_and_avwap_subparts(rig):
    e, clock, records, tick = rig
    e._one_cpu, e._books_cpu = .016, .032
    tick(1, {"step:greeks": .01, "edge snapshot": .001, "avwap:bars": .011,
             "avwap:indicator": .006, "avwap:panels": .02, "avwap": .038,
             "step:one-hz": .10, "step:books": .04})
    assert e._one_cpu is e._books_cpu is None
    tick(2, {"step:books": .02})
    clock.t = 60.
    tick(3, {})
    calls = records[0]["phase_calls"]
    worst = calls["one_hz"]["worst"]
    assert worst["thread_ms"] == 16.
    assert worst["parts_ms"] == {"avwap:bars": 11., "avwap:indicator": 6., "avwap:panels": 20.}
    assert calls["run_books"]["worst"]["thread_ms"] == 32.
    assert e._phase_clock() is None  # clock in fixture lacks the CPU timer


def test_avwap_cost_separates_bar_indicator_and_panels(rig):
    e, clock, _, _ = rig
    e.fut_id, e._gap_on, e.w0, e._ph = 0, False, None, {}
    def advance(s):
        clock.t += s
    e.avwap = NS(update=lambda *_: advance(.002))
    e.indpanel = NS(second=lambda *_: advance(.003), tick=lambda *_: advance(.004), live=False)
    for name in ("_revisit_feed", "_moneymap_feed", "_sidewatch_feed", "_tradecard_feed"):
        setattr(e, name, lambda *_: advance(.005))
    e._avwap_feed(100., dict(bid=[99.], ask=[101.], avg=[100.], bqty=[1], aqty=[2], ttq=[3]))
    assert e._ph == pytest.approx({"avwap:bars": .002, "avwap:indicator": .007, "avwap:panels": .020})
