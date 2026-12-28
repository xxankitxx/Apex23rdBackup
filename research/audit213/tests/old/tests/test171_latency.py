"""Generated inputs only. Deferred callbacks model a blocked file without starting a worker."""
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pytest

from apex import engine_main as em
from apex.engine import indpanel, tradecard


@pytest.fixture
def card(monkeypatch):
    engine = em.Engine.__new__(em.Engine)
    engine.mode, engine.day = "live", "2026-12-22"
    engine.now_dt = datetime(2026, 12, 22, 10)
    engine.champion = "test"
    book = SimpleNamespace(pos=None, trades=[])
    engine.books = {"test": book}
    pending, writes = [], []

    class Deferred:
        def __init__(self, target, name, daemon):
            assert name == "trade-card" and daemon
            self.target = target

        def start(self):
            pending.append(self.target)

        def join(self, timeout):
            assert 0 < timeout <= 5
            pending.remove(self.target)
            self.target()

        def is_alive(self):
            return self.target in pending

    monkeypatch.setattr(em, "threading", SimpleNamespace(Thread=Deferred, Lock=em.threading.Lock))
    monkeypatch.setattr(em, "log", lambda *_: None)
    monkeypatch.setattr(indpanel, "write_json", lambda _, v: writes.append(v) or True)
    monkeypatch.setattr(tradecard, "build", lambda _v, _tk, trade, *a, **kw: dict(held=True, key=trade["key"]))
    return engine, book, pending, writes


def test_flat_write_is_off_the_live_step_and_not_repeated(card):
    engine, _, pending, writes = card
    for second in range(1, 10):
        engine._tradecard_feed(second, True)
    assert not writes and len(pending) == 1
    pending.pop()()
    engine._tradecard_feed(10, True)
    assert writes == [tradecard.FLAT] and not pending


@pytest.mark.parametrize("start_held", [True, False])
def test_held_and_flat_write_in_request_order_even_if_first_delayed(card, start_held):
    engine, book, pending, writes = card
    pos = dict(key="synthetic", t_in=1, entry=3)
    for second, held in enumerate((start_held, not start_held), 1):
        book.pos = pos if held else None
        engine._tradecard_feed(second, True)
    assert not writes and len(pending) == 1
    pending.pop()()
    assert [v["held"] for v in writes] == [start_held, not start_held]
    assert writes[0 if start_held else 1]["key"] == "synthetic|1"
    assert not pending


@pytest.mark.parametrize("raises", [False, True])
def test_flat_refusal_is_retried_on_next_feed(card, monkeypatch, raises):
    engine, _, pending, writes = card
    def refuse(*_):
        if raises:
            raise PermissionError("busy")
        return False
    with monkeypatch.context() as patch:
        patch.setattr(indpanel, "write_json", refuse)
        engine._tradecard_feed(1, True)
        pending.pop()()
    engine._tradecard_feed(2, True)
    pending.pop()()
    assert writes == [tradecard.FLAT]


def test_simulated_card_still_immediate_and_no_disabled_write(card):
    engine, _, pending, writes = card
    engine._tradecard_feed(1, False)
    assert not pending and not writes
    engine.mode = "sim"
    engine._tradecard_feed(2, True)
    assert writes == [tradecard.FLAT] and not pending


def test_writer_start_failure_can_retry_first_fill(card, monkeypatch):
    engine, book, pending, writes = card
    book.pos = dict(key="first", t_in=1, entry=5)
    def failed_start(*_):
        raise RuntimeError("worker unavailable")
    with monkeypatch.context() as patch:
        patch.setattr(em.threading.Thread, "start", failed_start)
        with pytest.raises(RuntimeError, match="worker unavailable"):
            engine._tradecard_feed(1, True)
    engine._tradecard_feed(2, True)
    pending.pop()()
    assert len(writes) == 1 and writes[0]["key"] == "first|1"


def test_stop_saves_books_then_finishes_card_before_last_publication(card, monkeypatch):
    engine, _, pending, writes = card
    engine._tradecard_feed(1, True)
    monkeypatch.setattr(em.paper, "save_books", lambda *a, **kw: writes.append("books"))
    monkeypatch.setattr(em.paper, "save_status", lambda: {})
    engine._finish_checkpoints = lambda: None
    engine._account_logs = lambda _: None
    engine.t = SimpleNamespace(set=lambda *_: None)
    engine.eplog = None
    engine.watch = SimpleNamespace(close=lambda: None)
    engine.publish = lambda: writes.append("publish")
    engine.stop_path()
    assert not pending
    assert writes == ["books", tradecard.FLAT, "publish"]


def test_failed_held_write_does_not_discard_pending_flat(card, monkeypatch):
    engine, book, pending, writes = card
    book.pos = dict(key="first", t_in=1, entry=5)
    engine._tradecard_feed(1, True)
    book.pos = None
    engine._tradecard_feed(2, True)
    def fail(*a, **kw):
        raise ValueError("card error")
    def closed_log(*_):
        raise BrokenPipeError("log closed")
    monkeypatch.setattr(tradecard, "build", fail)
    monkeypatch.setattr(em, "log", closed_log)
    pending.pop()()
    assert writes == [tradecard.FLAT] and not engine._tc_busy
    assert "card error" in engine._tc_err


def test_full_handoff_rechecks_latest_state_on_next_feed(card):
    engine, book, pending, writes = card
    book.pos = dict(key="A", t_in=1, entry=5)
    engine._tradecard_feed(1, True)
    book.pos = None
    engine._tradecard_feed(2, True)
    book.pos = dict(key="B", t_in=3, entry=7)
    engine._tradecard_feed(3, True)
    assert not writes and len(pending) == 1
    pending.pop()()
    engine._tradecard_feed(4, True)
    pending.pop()()
    assert [v.get("key") for v in writes] == ["A|1", None, "B|3"]


def test_coherence_exact_hit_fractions_and_run_order():
    engine = em.Engine.__new__(em.Engine)
    values = [np.float64(0.3), np.nextafter(0.3, 0), np.float64("nan"), np.float64("inf")]
    changes = np.zeros(1)
    engine.m = SimpleNamespace(ltp=None, change=lambda *_: changes)
    calls = []
    def score(i, direction, market, delta):
        assert market is engine.m and delta is changes
        calls.append((i, direction))
        return scores[len(calls)-1]
    engine.flow = SimpleNamespace(run_score=score)
    engine.heroes = lambda: []
    assert engine.coherence() == (0.0, 0.0)
    for n in range(1, 2 * (2 * em.config.HERO_BAND + 1) + 1):
        heroes = [(i, "PE" if i % 2 else "CE", i) for i in range(n)]
        engine.heroes = lambda: heroes
        up = [(i, -1 if i % 2 else 1) for i in range(n)]
        for hits in range(n+1):
            calls.clear()
            scores = ([values[0]]*hits + [values[1]]*(n-hits)
                      + [values[2]]*hits + [values[3]]*(n-hits))
            expected = tuple(float(np.mean([v >= 0.3 for v in row])) for row in (scores[:n], scores[n:]))
            assert engine.coherence() == expected
            assert calls == up + [(i, -d) for i, d in up]
