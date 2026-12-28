"""Minute panel failure and shutdown tests. No feed, files or application loop."""
from threading import Event
from types import SimpleNamespace as NS

import pytest

from apex import engine_main as em


def _engine():
    e = em.Engine.__new__(em.Engine)
    e.mode = "live"
    e._rv_m = e._mm_m = e._sw_m = -1
    e._err_t = {}
    e.fut_id, e._gap_on, e.w0, e._ph = 0, False, None, {}
    e.avwap = NS(update=lambda *_: None)
    e.indpanel = NS(second=lambda *_: None, tick=lambda *_: None, live=True)
    e._tradecard_feed = e._shadow_write = e._agree_write = lambda *_: None
    return e


def _step(e):
    e._avwap_feed(120., dict(bid=[99.], ask=[101.], avg=[100.], bqty=[1], aqty=[2], ttq=[3]))


def _fail(*_):
    raise BrokenPipeError("unavailable")


def test_failed_start_is_retried_and_replacement_is_joined(monkeypatch):
    e = _engine()
    worker = em._MinuteWorker
    entered, release, exited = Event(), Event(), Event()

    def partial(name):
        return _fail() if name == "money-map" else worker(name)

    def blocked():
        entered.set()
        release.wait(4)
        e._mm_busy = False
        exited.set()

    with monkeypatch.context() as patch:
        patch.setattr(em, "_MinuteWorker", partial)
        patch.setattr(em, "log", _fail)
        e._start_minute_workers()
    try:
        assert len(e._minute_workers) == 2
        e._send_minute("money-map", blocked, "_mm", 42)
        assert entered.wait(2) and e._mm_busy
        assert e._stop_minute_workers(.1) == ["money-map"]
        assert e._stop_minute_workers(0) == ["money-map"]
        with pytest.raises(RuntimeError):
            e._send_minute("side-watch", _fail, "_sw", 42)
        assert e._sw_m == -1 and not getattr(e, "_sw_busy", False)
    finally:
        release.set()
        assert not e._stop_minute_workers(2)
        assert exited.wait(2)
    assert not e._mm_busy and e._mm_m == 42
    assert not e._stop_minute_workers(0)


def test_retired_worker_is_recovered_in_running_engine():
    e = _engine()
    seen = Event()
    def record():
        e._rv_busy = False
        seen.set()

    e._start_minute_workers()
    try:
        old = e._minute_workers["premium-hold"]
        old.close()
        assert old.join(2)
        e._send_minute("premium-hold", record, "_rv", 14)
        assert seen.wait(2)
        assert e._minute_workers["premium-hold"] is not old
    finally:
        assert not e._stop_minute_workers(2)
    assert not e._rv_busy and e._rv_m == 14


def test_failed_handoff_and_failed_log_still_dispatch_other_panels(monkeypatch):
    e = _engine()
    mm, sw, rv = Event(), Event(), Event()

    def panel(name, prefix, seen):
        def done():
            setattr(e, prefix + "_busy", False)
            seen.set()

        def run(*_):
            if getattr(e, prefix + "_m") < 1:
                e._send_minute(name, done, prefix, 1)
        return run

    e._revisit_feed = panel("premium-hold", "_rv", rv)
    e._moneymap_feed = panel("money-map", "_mm", mm)
    e._sidewatch_feed = panel("side-watch", "_sw", sw)
    monkeypatch.setattr(em, "log", _fail)
    e._start_minute_workers()
    try:
        with monkeypatch.context() as patch:
            patch.setattr(e._minute_workers["premium-hold"], "submit", _fail)
            _step(e)
            assert mm.wait(2) and sw.wait(2)
            assert e._minute_batch is None and e._rv_m == -1 and not e._rv_busy
            assert not rv.is_set()
        _step(e)
        assert rv.wait(2) and not e._rv_busy and e._rv_m == 1
    finally:
        assert not e._stop_minute_workers(2)


def test_panel_preparation_failure_and_broken_logger_leave_other_feeds_running(monkeypatch):
    e = _engine()
    seen = []
    e._revisit_feed = _fail
    e._moneymap_feed = lambda *_: seen.append("money")
    e._sidewatch_feed = lambda *_: seen.append("side")
    e._tradecard_feed = lambda *_: seen.append("card")
    monkeypatch.setattr(em, "log", _fail)
    e._start_minute_workers()
    try:
        _step(e)
        assert e._minute_batch is None and seen == ["money", "side", "card"]
    finally:
        assert not e._stop_minute_workers(2)


def test_busy_premium_producer_cannot_lose_alert_at_drain_boundary(monkeypatch):
    e = _engine()
    e.day, e.w0 = "D", "E"
    e.revisit = NS(day=e.day, expiry=e.w0)
    e._rv_m, e._rv_busy = 1, True
    alerts, sounds = [], []
    e.ev = lambda *a: alerts.append(a)
    monkeypatch.setattr(em.audio, "play", sounds.append)

    def finish():
        e._rv_lines = ["ready"]
        e._rv_busy = False

    class DuringIteration(list):
        # Force a producer completion between the consumer's list read and clear.
        def __iter__(self):
            finish()
            return super().__iter__()

    e._rv_lines = DuringIteration()
    data = NS(t_open=0.)
    e._revisit_feed(120., data, False)
    if e._rv_busy:
        finish()
    e._revisit_feed(121., data, False)
    e._revisit_feed(122., data, False)
    assert alerts == [("PREMIUM", "ready")] and sounds == ["premium"]


def test_pending_slot_rejects_overwrite_then_drains_in_order():
    entered, release = Event(), Event()
    calls = []
    def blocked():
        entered.set()
        release.wait(4)
        calls.append(1)

    worker = em._MinuteWorker("unit")
    try:
        worker.submit(blocked)
        assert entered.wait(2)
        worker.submit(lambda: calls.append(2))
        with pytest.raises(RuntimeError):
            worker.submit(lambda: calls.append(3))
        worker.close()
        assert not worker.join(0)
    finally:
        release.set()
        worker.close()
        assert worker.join(2)
    assert calls == [1, 2]


def test_busy_rollover_waits_for_prior_session_before_loading_or_replacing(monkeypatch):
    from apex.engine import moneymap, sidewatch
    e = _engine()
    e.day, e.w0 = "new", "E"
    e.moneymap = e.sidewatch = NS(day="old", expiry="E")
    e._sw_busy = e._mm_busy = True
    monkeypatch.setattr(moneymap, "load_book", lambda *_: pytest.fail("prior book still being saved"))
    monkeypatch.setattr(sidewatch, "Live", lambda *_: pytest.fail("prior panel still being written"))
    e._moneymap_feed(120., NS(), True)
    e._sidewatch_feed(120., NS(), True)
    assert e.sidewatch.day == e.moneymap.day == "old"


def test_managed_dispatch_once_per_closed_minute_with_engine_stop(monkeypatch):
    from apex.engine import council, indpanel, moneymap
    e = _engine()
    e.day, e.w0 = "D", "E"
    e._rv_path, e._mm_path, e._sw_path = "rv", "mm", "sw"
    e.pressure = NS(oi={1: 5}, expiry="E", chain_age=.5)
    data = NS(t_open=0., i=2, fwd=[1., 2., 3.])
    monkeypatch.setitem(council._DAYS, ("D", "E"), data)
    monkeypatch.setattr(moneymap, "snapshot_of", lambda _: ({1: 2}, {3: 4}))
    monkeypatch.setattr(moneymap, "book_path", lambda _: "saved")
    writes, calls, workers = [], [], []
    monkeypatch.setattr(indpanel, "write_panel", lambda path, obj: writes.append(path))
    e.revisit = NS(day="D", expiry="E", events=[], view=lambda m: {}, minute=lambda m, day: calls.append(("rv", m)))
    e.moneymap = NS(day="D", expiry="E", saved=lambda: {}, minute=lambda m, *_: calls.append(("mm", m)))
    e.sidewatch = NS(day="D", expiry="E", err=None, minute=lambda day, i: calls.append(("sw", i)) or {})

    def loop():
        workers.extend(e._minute_workers.values())
        _step(e)
        _step(e)

    e._run_loop = loop
    e.run()
    assert sorted(calls) == [("mm", 1), ("rv", 1), ("sw", 2)]
    assert sorted(writes) == ["mm", "rv", "saved", "sw"]
    assert not any((e._rv_busy, e._mm_busy, e._sw_busy))
    assert len(workers) == 3 and all(w.join(0) for w in workers)
