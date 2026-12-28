"""Minute display threads run independently of the feed and portfolio saver."""
from types import SimpleNamespace
from threading import Event, current_thread

import pytest

from apex import engine_main as em


def live():
    e = em.Engine.__new__(em.Engine)
    e.mode = 'live'
    e._rv_m = e._mm_m = e._sw_m = -1
    return e


def test_writer_isolation_reuse_and_stop():
    e = live()
    entered, release, done = Event(), Event(), Event()
    calls = []
    def blocked():
        entered.set()
        release.wait(8)
        e._rv_busy = False

    def quick():
        calls.append(current_thread())
        e._sw_busy = False
        done.set()

    e._start_minute_workers()
    workers = e._minute_workers.copy()
    try:
        e._start_minute_workers()
        assert len(workers) == 3 and e._minute_workers == workers
        e._send_minute("premium-hold", blocked, "_rv", 1)
        assert entered.wait(3) and e._rv_busy
        # A blocked file in one panel cannot make another panel queue behind it.
        for m in range(20):
            done.clear()
            e._send_minute("side-watch", quick, "_sw", m)
            assert done.wait(3)
            assert not e._sw_busy and e._sw_m == m
        assert len(calls) == 20 and len(set(calls)) == 1
        assert calls[0].name == "side-watch"
        assert e._stop_minute_workers(.05) == ["premium-hold"]
    finally:
        release.set()
        e._stop_minute_workers()
        assert all(w.join(3) for w in workers.values())
    assert not e._rv_busy


def test_close_drains_admitted_work_and_rejects_late_tasks():
    worker = em._MinuteWorker('test-panel')
    called = []
    worker.submit(lambda: called.append(1))
    worker.close()
    assert worker.join(2) and called == [1]
    with pytest.raises(RuntimeError):
        worker.submit(lambda: called.append(2))
    assert called == [1]


def test_writer_raises_with_bad_logger(monkeypatch):
    def fail(*_):
        raise ValueError('file unavailable')

    monkeypatch.setattr(em, 'log', fail)
    worker = em._MinuteWorker('test-panel')
    seen = Event()
    def first():
        seen.set()
        fail()

    try:
        worker.submit(first)
        assert seen.wait(3)
        second = Event()
        worker.submit(second.set)
        assert second.wait(3)
    finally:
        worker.close()
        assert worker.join(3)


def test_launch_failure_retries_same_minute(monkeypatch):
    e = live()
    def fail(*_, **kw):
        raise RuntimeError('start blocked')

    with monkeypatch.context() as m:
        m.setattr(em.threading, 'Thread', fail)
        m.setattr(em, 'log', fail)
        e._start_minute_workers()
        assert not e._minute_workers
        with pytest.raises(RuntimeError):
            e._send_minute("money-map", fail, "_mm", 42)
        assert not e._mm_busy and e._mm_m == -1
    done = Event()
    def run():
        e._mm_busy = False
        done.set()

    try:
        e._send_minute("money-map", run, "_mm", 42)
        assert done.wait(3) and not e._mm_busy and e._mm_m == 42
    finally:
        assert not e._stop_minute_workers(3)


def test_sim_stays_synchronous():
    e = live()
    e.mode = "sim"
    e._start_minute_workers()
    assert not hasattr(e, "_minute_workers")
    seen = []
    e._send_minute("premium-hold", lambda: seen.append(current_thread()), "_rv", 5)
    assert seen == [current_thread()]


def test_runtime_shutdown_on_error():
    e = live()
    workers = []
    def fail():
        workers.extend(e._minute_workers.values())
        raise ValueError("loop stopped")
    e._run_loop = fail
    with pytest.raises(ValueError):
        e.run()
    assert len(workers) == 3 and all(w.join(3) for w in workers)

def test_money_snapshot_failure_does_not_consume_the_minute(monkeypatch):
    from apex.engine import moneymap

    e = live()
    e.mode, e.day, e.w0 = "sim", "2026-12-21", "2026-12-22"
    e._mm_path = ""
    calls = []
    e.moneymap = SimpleNamespace(day=e.day, expiry=e.w0, minute=lambda *args: calls.append(args))
    e.pressure = SimpleNamespace(oi={"25200": {"call": 12}}, expiry=e.w0, chain_age=0.125)
    L = SimpleNamespace(t_open=60., i=0, fwd=[25200.])

    def fail(_):
        raise ValueError("unavailable")

    monkeypatch.setattr(moneymap, "snapshot_of", fail)
    with pytest.raises(ValueError):
        e._moneymap_feed(180., L, False)
    assert e._mm_m == -1 and not getattr(e, "_mm_busy", False)
    monkeypatch.setattr(moneymap, "snapshot_of", lambda _: ({"q": 1}, {"oi": 2}))
    e._moneymap_feed(181., L, False)
    e._moneymap_feed(182., L, False)
    assert calls == [(1, 25200., e.pressure.oi, {"q": 1}, .125, {"oi": 2})]
    assert not e._mm_busy and e._mm_m == 1


def test_partial_panel_failure_still_dispatches_other_ready_jobs():
    e = live()
    e.fut_id, e._gap_on, e.w0, e._ph = 0, False, None, {}
    e._err_t = {}
    e.avwap = SimpleNamespace(update=lambda *_: None)
    e.indpanel = SimpleNamespace(second=lambda *_: None, tick=lambda *_: None, live=True)
    done, seen, barrier = Event(), [], Event()

    def bad():
        raise OSError("display output refused")

    def start():
        seen.append(barrier.is_set())
        e._rv_busy = False
        done.set()

    def dispatch(*_):
        e._send_minute("premium-hold", start, "_rv", 12)

    def fail_shadow():
        barrier.set()
        bad()

    e._revisit_feed = dispatch
    e._sidewatch_feed = e._moneymap_feed = e._tradecard_feed = lambda *_: None
    e._shadow_write = fail_shadow
    e._start_minute_workers()
    try:
        with pytest.raises(OSError):
            e._avwap_feed(100., dict(bid=[99.], ask=[101.], avg=[100.], bqty=[1], aqty=[2], ttq=[3]))
        assert done.wait(3) and seen == [True]
        assert not e._rv_busy and e._rv_m == 12 and e._minute_batch is None
    finally:
        assert not e._stop_minute_workers(3)
