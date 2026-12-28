"""Isolated shadow display fault tests. All writers and inputs are synthetic."""
from datetime import datetime
from threading import Event
from types import SimpleNamespace as NS

import pytest

from apex import engine_main as em


def test_shadow_stall_limit_and_delayed_shutdown(monkeypatch):
    entered, release = Event(), Event()
    calls, messages = [], []
    monkeypatch.setattr(em, "log", messages.append)

    def write(path, view):
        calls.append(view)
        if view == 0:
            entered.set()
            assert release.wait(3)
        return True

    writer = em._ShadowWriter(write)
    try:
        writer.submit("display", 0)
        assert entered.wait(2)
        worker = writer.worker
        for i in range(1, 1001):
            writer.submit("display", i)
        assert len(writer.pending) == 2 and writer.superseded == 998
        writer.close(0)
        assert worker.is_alive() and any("pending" in m for m in messages)
        with pytest.raises(RuntimeError, match="closed"):
            writer.submit("display", 1001)
    finally:
        release.set()
        writer.close(3)
    assert not worker.is_alive() and not writer.pending
    assert calls == [0, 999, 1000]
    recovery = [m for m in messages if "superseded" in m]
    assert len(recovery) == 1 and "998" in recovery[0]


@pytest.mark.parametrize("refused", [True, False])
def test_shadow_fault_and_broken_logger_still_drain(monkeypatch, refused):
    entered, release = Event(), Event()
    calls, messages = [], []

    def write(path, view):
        calls.append(view)
        if view < 3:
            if refused:
                return False
            raise OSError("injected write failure")
        return True

    def warn(message):
        messages.append(message)
        entered.set()
        release.wait(3)
        raise BrokenPipeError("broken console")

    monkeypatch.setattr(em, "log", warn)
    writer = em._ShadowWriter(write)
    try:
        writer.submit("display", 1)
        assert entered.wait(2)
        worker = writer.worker
        # No console or file I/O may hold the handoff lock.
        assert writer.condition.acquire(timeout=.5)
        writer.condition.release()
        writer.submit("display", 2)
        writer.submit("display", 3)
    finally:
        release.set()
        writer.close(3)
    assert not worker.is_alive() and not writer.pending
    assert calls == [1, 2, 3]
    assert len(messages) == 1


def test_shadow_idle_retirement_and_restart():
    calls = []
    writer = em._ShadowWriter(lambda path, view: calls.append(view))
    writer.IDLE_S = .05
    try:
        with writer.condition:
            writer.submit("display", 1)
            worker = writer.worker
        worker.join(2)
        assert not worker.is_alive() and writer.worker is None
        with writer.condition:
            writer.submit("display", 2)
            replacement = writer.worker
        assert replacement is not worker
    finally:
        writer.close(3)
    assert not replacement.is_alive()
    assert calls == [1, 2]


def test_shadow_cache_refreshes_on_day_account_and_map_change(monkeypatch):
    from apex.engine import track
    monkeypatch.setattr(track, "load", lambda: {})
    e = em.Engine.__new__(em.Engine)
    e.mode, e.champion = "live", "A"
    frames = []
    e._shadow_writer = NS(submit=lambda path, view: frames.append(view))
    e.now_dt = datetime(2026, 12, 21, 10)
    e.day = str(e.now_dt.date())
    e.books = {"B": NS(pos=None, trades=[dict(pnl_pts=10)])}
    e._shadow_write()
    e.now_dt = datetime(2026, 12, 22, 10)
    e.day = str(e.now_dt.date())
    e.books["B"] = NS(pos=None, trades=[dict(pnl_pts=-5)])
    e._shadow_write()
    e.champion = "C"
    e.books["B"] = NS(pos=None, trades=[dict(pnl_pts=3)])
    e._shadow_write()
    e.books = {"B": NS(pos=None, trades=[dict(pnl_pts=2)])}
    e._shadow_write()
    assert [v["rows"][0]["pts"] for v in frames] == [10, -5, 3, 2]
    assert [v["rows"][0]["trades"][0]["p"] for v in frames] == [10, -5, 3, 2]


def test_shadow_stops_after_final_publish_and_book_save(monkeypatch):
    e = em.Engine.__new__(em.Engine)
    e.mode, e.books, e.day = "live", {"A": object()}, "2026-12-22"
    e.t = NS(set=lambda *args: None)
    e.eplog = None
    e.watch = NS(close=lambda: None)
    e.day_is_over = lambda: False
    e._safe = lambda name, fn, default=None: fn()
    calls = []
    e._account_logs = lambda active: calls.append("logs")
    e.publish = lambda: calls.append("publish")
    e._shadow_writer = NS(close=lambda: calls.append("shadow"))
    monkeypatch.setattr(em, "log", lambda msg: None)
    monkeypatch.setattr(em.config, "SUMMIT_LIVE_PARALLEL", False)
    monkeypatch.setattr(em.paper, "save_books", lambda b, d, full: calls.append(("books", full)))
    monkeypatch.setattr(em.paper, "save_status", lambda: {})
    e.stop_path()
    assert calls == [("books", True), "logs", "publish", "shadow"]
