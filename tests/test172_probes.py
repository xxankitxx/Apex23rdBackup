"""Publication timing with a generated dashboard, fake clocks and in-memory sinks."""
import json
from datetime import datetime
from types import SimpleNamespace as NS

import pytest

from apex import engine_main as em


@pytest.fixture
def rig(monkeypatch):
    e = em.Engine.__new__(em.Engine)
    e.mode, e.day = "live", "2026-12-22"
    e.now_dt, e.now_s = datetime(2026, 12, 22, 10, 0, 0, 123000), 1.
    clock = NS(ns=1_000_000_000, cpu=0, msgs=0, costs=[1, 2, 3, 4])
    records, writes = [], []

    def seconds():
        return clock.ns / 1e9

    def phase(i):
        clock.ns += clock.costs[i] * 1_000_000
        return []

    def write(state, raw):
        phase(3)
        clock.cpu += 15_625_000
        clock.msgs += 17
        writes.append((state, raw))

    monkeypatch.setattr(em, "time", NS(perf_counter_ns=lambda: clock.ns, thread_time_ns=lambda: clock.cpu,
                                       perf_counter=seconds, monotonic=seconds))
    monkeypatch.setattr(em, "event_today", lambda *_: None)
    monkeypatch.setattr(em, "attach_quotes", lambda *_: None)
    monkeypatch.setattr(em, "log", lambda *_: None)
    monkeypatch.setattr(em.paper, "save_status", lambda: {})
    monkeypatch.setattr(em, "_append_jsonl", lambda path, row: records.append(json.loads(json.dumps(row))))
    e.t = NS(c=lambda k: clock.msgs if k == "msgs" else 0)
    e.blob = NS(write_state=write)
    e.m = NS(snap={}, change=lambda *_: None, ltp=None)
    e.items, e.oi_hist, e.events = [dict(kind="opt")], [], []
    e.champion, e.books, e.ctx, e.lstate = "test", {}, {}, {}
    e.heroes, e._slow_parts = lambda: phase(0), lambda: phase(2)
    e.guard = NS(view=lambda *_: phase(1))
    e.pressure = NS(view=lambda *_: None, chain_view=lambda *_: None)
    e.straddle = e.bank = e.lag = e.force = NS(view=lambda: None)
    e.gex = NS(v=None)
    e.fut_book = e._conductor_view = e._session_open_epoch = lambda: None
    e._health_published = e._display_hints = e.iv_change = e.lateness = lambda *_: None
    e.last_publish, e._last_warm = 0., 1.
    e.tick_nopublish = lambda: True
    e._ph = {}
    for name in ("domino w0 w1 loop_ms atm_iv_interp engine_ok_s last_reason advisors fut_id "
                 "_day_hi _day_lo eplog gates spot_id").split():
        setattr(e, name, None)
    return e, clock, records, writes


@pytest.mark.parametrize("previous,expected", [(13.073, 13.07), (0, None), (-1, None), (float("nan"), None)])
def test_vix_previous_close_published_from_registry_including_id_zero(rig, previous, expected):
    e, _, _, writes = rig
    e.key = {"INDIAVIX|SPOT": 0}
    e.m.snap["close"] = [previous]
    e.publish()
    assert writes[-1][0]["vix_prev"] == expected


def test_scheduled_and_immediate_share_one_minute_without_phase_double_count(rig):
    e, clock, records, writes = rig
    assert e.tick()
    e._loop_stat(10.)
    clock.costs = [2, 1, 4, 30]
    ctx = {"_lead_push": "exit"}
    e._publish_lead_cycle(ctx)
    assert not ctx and e.tick() and len(writes) == 2
    assert "publish exit" in e._ph and "publish" not in e._ph
    e._loop_stat(37.)
    assert not records
    clock.ns = 60_000_000_000
    e.publish()
    e._loop_stat(37.)
    assert len(records) == 1
    row = records[0]
    assert row["ph"]["publish"][1] == 10. and row["ph"]["publish exit"][1] == 37.
    assert row["publication"] == dict(
        n=2, sampled=2, oversize=0, max_ms=37., p95_ms=37., p99_ms=37.,
        worst=dict(mkt="10:00:00.123", ms=37., thread_cpu_ms=15.625, feed_updates_during_publish=17,
                   phases_ms=dict(rows_display=2., state=1., slow_parts=4., write_state=30.)))
    assert "publication" not in e.perf
    assert all("publication" not in state and state["perf"] is None and raw == [] for state, raw in writes)
    clock.ns += 60_000_000_000
    e._loop_stat(1.)
    assert records[1]["publication"]["n"] == 1


def test_percentiles_and_memory_bound():
    p = em._PublicationStats()
    for i in range(100):
        p.add(i * 1_000_000, datetime(2026, 1, 1), None, None, (0, 0, 0, i * 1_000_000))
    assert p.report()["p95_ms"] == 95 and p.report()["p99_ms"] == 99
    for i in range(5000):
        p.add(0, None, None, None, (0, 0, 0, 0))
    row = p.report()
    assert row["sampled"] == 4096 and row["n"] == 5100
    assert row["max_ms"] == 99 and row["worst"]["phases_ms"]["write_state"] == 99


def test_unavailable_counters_and_failed_probe_do_not_break_publication(rig, monkeypatch):
    e, _, records, writes = rig

    def fail(*_):
        raise RuntimeError("no clock")

    monkeypatch.setattr(em.time, "thread_time_ns", fail)
    e.t.c = lambda k: fail() if k == "msgs" else 0
    e.publish()
    monkeypatch.setattr(em.time, "perf_counter_ns", fail)
    e._publish_lead_cycle({"_lead_push": "entry"})
    assert e.last_publish > 0 and len(writes) == 2
    e._loop_stat(20.)
    e._perf_minute(e._lp, True, True)
    pub = records[0]["publication"]
    assert pub["n"] == 1 and pub["worst"]["thread_cpu_ms"] is None
    assert pub["worst"]["feed_updates_during_publish"] is None
    monkeypatch.setattr(em._PublicationStats, "report", fail)
    e._perf_minute(e._lp, True, True)
    assert records[1]["n"] == 1 and "publication" not in records[1]


def test_skips_and_write_failures_are_not_completed_calls(rig):
    e, _, records, writes = rig
    e.items = []
    e.publish()
    e.items = [dict(kind="opt")]

    def fail(state, raw):
        raise OSError("write failed")

    e.blob.write_state = fail
    with pytest.raises(OSError, match="write failed"):
        e.publish()
    e._loop_stat(1.)
    e._perf_minute(e._lp, True, True)
    assert not writes and records[0]["publication"]["n"] == 0


def test_nonlive_never_probes_or_changes_profile(rig, monkeypatch):
    e, _, records, writes = rig
    e.mode = "sim"
    monkeypatch.setattr(em, "_publish_clock", lambda: pytest.fail("live only"))
    e.publish()
    e._loop_stat(1.)
    e._perf_minute(e._lp, False, True)
    assert len(writes) == 1 and "publication" not in records[0]


def test_oversize_skips_separate_from_successes(rig):
    e, _, records, writes = rig
    for skip in (True, True, False, True):
        e.blob.last_state_oversize = skip
        e.publish()
        e._loop_stat(10.)
    e._perf_minute(e._lp, True, True)
    assert records[0]["publication"]["n"] == 1
    assert records[0]["publication"]["oversize"] == 3
