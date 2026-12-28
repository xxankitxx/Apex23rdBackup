"""Cash worker tests with synthetic clocks, clients and files only."""
import io
import json
import sys
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from apex import breadth_live as cash

DAY = "2026-12-22"
T = datetime(2026, 12, 22, 10, tzinfo=cash.config.IST).timestamp()
ROW = "NSE,A,1,2,2,2,10,2026-12-22 10:00:00,1SEC"


def basket():
    return cash.Basket(DAY, {"A": (100., "index")}, {"A": "4.1!1"}, {"A": "A"})


@pytest.mark.parametrize("connected,state", [(True, "connected"), (False, "disconnecting")])
def test_dead_reader_cannot_wait_for_disconnect_forever(monkeypatch, connected, state):
    b = basket()
    b.client = SimpleNamespace(connected=connected, eio=SimpleNamespace(state=state))
    guard = cash.ReaderGuard(b, {}, cash.threading.Event())
    guard.reader = SimpleNamespace(is_alive=lambda: False)
    monkeypatch.setattr(cash.threading, "Thread", Mock(side_effect=AssertionError))
    guard.maintain(1)
    guard.maintain(3)
    assert b.status == "Candle disconnect unconfirmed"
    guard.maintain(62)
    with pytest.raises(TimeoutError, match="unconfirmed"):
        guard.maintain(63)
    assert guard.reader is None


def test_confirmed_disconnect_can_restart_once(monkeypatch):
    b = basket()
    b.client = SimpleNamespace(connected=True)
    guard = cash.ReaderGuard(b, {}, cash.threading.Event())
    worker = Mock()
    monkeypatch.setattr(cash.threading, "Thread", lambda **kw: worker)
    guard.maintain(1)
    b.client.connected = False
    guard.maintain(61)
    guard.maintain(62)
    worker.start.assert_called_once()
    assert b.client is None


@pytest.mark.parametrize("phase,wait", [("start", 0), ("connect", 0), ("join", 0),
                                        ("disconnect", 0), ("backoff", 60)])
def test_progress_independent_of_publication_and_ticks(phase, wait):
    b = basket()
    guard = cash.ReaderGuard(b, {}, cash.threading.Event())
    guard.reader = SimpleNamespace(is_alive=lambda: True)
    b.progress(phase, wait, 1)
    guard.maintain(61+wait)
    assert b.receive(ROW, 0, T)
    assert b.snapshot(T)["reader"]["stage"] == phase
    with pytest.raises(TimeoutError):
        guard.maintain(62+wait)


def test_stuck_wall_clock_and_retired_generation(monkeypatch):
    b = basket()
    clock = [100.]
    events = []
    stop = cash.threading.Event()
    def wait(delay):
        clock[0] += delay
        assert clock[0] < 145
        if b.reader_stage[0] == "backoff":
            stop.set()
        return stop.is_set()
    stop.wait = wait
    monkeypatch.setattr(cash, "time", SimpleNamespace(time=lambda: T, monotonic=lambda: clock[0]))
    class Client:
        connected = False
        def on(self, key, fn):
            self.callback = fn
        def connect(self, *args, **kw):
            events.append(b.reader_stage[0])
            self.connected = True
        def emit(self, *args):
            events.append(b.reader_stage[0])
            assert self.callback(ROW)
        def disconnect(self):
            events.append(b.reader_stage[0])
            self.connected = False
            assert not self.callback(ROW)
    monkeypatch.setitem(sys.modules, "socketio", SimpleNamespace(Client=lambda **kw: Client()))
    monkeypatch.setitem(sys.modules, "truststore", SimpleNamespace(inject_into_ssl=lambda: None))
    monkeypatch.setattr(cash, "ordered", lambda c: None)
    cash.listen(b, {}, stop)
    assert events == ["connect", "join", "disconnect"]
    assert b.status == "Candle feed silent"
    assert b.stats["retired"] == 1 and b.snapshot(T)["fresh"] == 0
    assert b.reader_health()["last_disconnect"]["at"] == T
    assert clock[0] == 138

def test_publish_failure_then_recovery_with_wall_rollback(monkeypatch, tmp_path):
    # Actual publisher loop with a synthetic table and a denied first file swap.
    clock = [T, 100.]
    outcomes = iter([True] * 4 + [False])
    captured = []
    class Stop:
        def is_set(self):
            return False
        def set(self):
            pass
        def wait(self, delay):
            clock[0] -= 2
            clock[1] += 2
    def write(path, data, **kw):
        captured.append(json.loads(data))
        return len(captured) != 2
    def sample(table):
        clock[1] += .025
        return {"marks": {}}
    monkeypatch.setattr(cash, "publication_path", lambda: tmp_path / "test.json")
    monkeypatch.setattr(cash, "roster", lambda: {})
    monkeypatch.setattr(cash, "resolve", lambda *_: ({}, {}))
    monkeypatch.setattr(cash, "parent_open", lambda _: next(outcomes))
    monkeypatch.setattr(cash, "threading", SimpleNamespace(Event=Stop, Lock=cash.threading.Lock))
    monkeypatch.setattr(cash, "time", SimpleNamespace(time=lambda: clock[0], monotonic=lambda: clock[1],
                                                    time_ns=lambda: 1))
    monkeypatch.setattr(cash.config, "LOG_DIR", tmp_path)
    monkeypatch.setattr(cash.config, "now_ist", lambda: datetime.fromisoformat(DAY))
    monkeypatch.setattr(cash.fsutil, "write_text", write)
    monkeypatch.setitem(sys.modules, "apex.table", SimpleNamespace(Table=lambda: SimpleNamespace(close=lambda: None)))
    monkeypatch.setitem(sys.modules, "apex.dashboard_anchors", SimpleNamespace(
        Anchors=lambda day: SimpleNamespace(sample=sample)))
    for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
        monkeypatch.setenv(key, "1")
    cash.main(io.BytesIO(json.dumps(dict(bytes=1, day=DAY, auth={})).encode() + b"\nx"))
    logs = [json.loads(row) for row in (tmp_path / "observer.log").read_text().splitlines()]
    assert [row["consecutive_failures"] for row in logs] == [0, 1, 0]
    assert [row["writes"] for row in logs] == [1, 1, 2]
    assert logs[0]["last_write"] == logs[1]["last_write"] == T
    assert logs[2]["last_write"] == T-4 and logs[2]["writes_failed"] == 1
    assert captured[2]["previous_write"] == T
    assert captured[2]["last_failure"] == dict(at=T-2, stage="write")
    assert captured[2]["previous_cycle_ms"]["anchors"] == 25.
    assert captured[2]["previous_write_age_s"] == logs[2]["max_write_gap_s"] == 4.05
    assert captured[3]["max_write_gap_s"] == 4.05
    assert captured[2]["made"] == T-4 and captured[2]["max_gap"] == pytest.approx(2.03, abs=.011)


@pytest.mark.skipif(cash.os.name != "nt", reason="Windows observer")
def test_private_marker_remains_readable_after_child_close():
    name = "apex_cash_test_" + cash.os.urandom(16).hex()
    parent = cash._Stages(name)
    child = cash._Stages(name)
    try:
        assert parent.stalled() == {}
        child.writes = 7
        child.failures = 3
        child.mark("anchors")
        child.close()
        observed = parent.stalled()
        assert observed["stage"] == "anchors" and observed["stage_s"] >= 0
        assert observed["writes"] == 7 and observed["writes_failed"] == 3
    finally:
        child.close()
        parent.close()


def test_stalled_child_logged_after_termination(monkeypatch, tmp_path):
    # Run the existing bootstrap synchronously. No child process or worker thread.
    from subprocess import TimeoutExpired
    events = []
    clock = [0.]
    class Inline:
        ident = 1
        def __init__(self, target, **kw):
            self.start = target
        def join(self, timeout):
            pass
        def is_alive(self):
            return False
    def advance(interval):
        clock[0] += interval
        assert clock[0] <= 46
        return False
    proc = Mock(stdin=io.BytesIO())
    proc.poll.side_effect = lambda: 0 if events else None
    proc.wait.side_effect = [TimeoutExpired("fake", 3), 0]
    proc.terminate.side_effect = lambda: events.append("terminated")
    monkeypatch.setattr(cash, "threading", SimpleNamespace(Event=cash.threading.Event, Thread=Inline))
    monkeypatch.setattr(cash, "time", SimpleNamespace(monotonic=lambda: clock[0], time=lambda: T-clock[0]))
    monkeypatch.setattr(cash, "_log", lambda **kw: events.append(kw))
    stages = SimpleNamespace(stalled=lambda: dict(stage="write", stage_s=46))
    with pytest.raises(TimeoutError, match="publication stalled"):
        cash._supervise(proc, [b"x"], SimpleNamespace(wait=advance), tmp_path / "test.json", stages=stages)
    assert events == ["terminated", dict(stage="write", stage_s=46, status="Breadth publication stalled",
                                          stalled_s=46)]
    assert proc.stdin.closed

def test_connection_error_redacted_and_graceful_retry(monkeypatch):
    b = basket()
    stop = cash.threading.Event()
    attempts, delays = [], []
    def wait(delay):
        if stop.is_set():
            return True
        delays.append(delay)
        assert len(delays) <= 2
        return stop.is_set()
    stop.wait = wait
    class Fake:
        connected = False
        def on(self, event, fn):
            attempts.append(fn)
        def connect(self, *args, **kwargs):
            if len(attempts) == 1:
                raise TimeoutError("private socket detail")
            assert b.last_disconnect["reason"] == "Candle connection timed out"
            assert "private" not in json.dumps(b.snapshot(T))
            self.connected = True
        def emit(self, *args):
            assert not attempts[0](ROW)
            assert attempts[1](ROW)
            stop.set()
        def disconnect(self):
            self.connected = False
    monkeypatch.setitem(sys.modules, "socketio", SimpleNamespace(Client=lambda **kw: Fake()))
    monkeypatch.setitem(sys.modules, "truststore", SimpleNamespace(inject_into_ssl=lambda: None))
    monkeypatch.setattr(cash, "ordered", lambda c: None)
    monkeypatch.setattr(cash, "time", SimpleNamespace(time=lambda: T, monotonic=lambda: 100.))
    cash.listen(b, {}, stop)
    assert b.client is None and b.attempts == 2
    assert b.stats["retired"] == b.stats["accepted"] == 1
    assert delays == [2]


def test_disabled_diagnostics_do_not_prevent_progress(monkeypatch):
    def denied(*args, **kw):
        raise OSError("private failure message")
    monkeypatch.setattr(cash.mmap, "mmap", denied)
    state = cash._Stages("apex_cash_test")
    state.mark("write")
    assert state.stalled() == {}
    state.close()
