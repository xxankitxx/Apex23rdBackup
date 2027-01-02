"""Generated worker and gateway tests. No app, network, mapping or worker startup."""
import ast
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace
import threading
from unittest.mock import Mock


def definitions(file, names, **values):
    # Load just the production methods under test without running the gateway
    # decorators, application imports, configuration or shared-memory setup.
    source = Path(__file__).resolve().parents[1] / "apex" / file
    tree = ast.parse(source.read_text(encoding="utf-8-sig"))
    tree.body = [node for node in tree.body if getattr(node, "name", None) in names or
                 isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) in names]
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            node.decorator_list.clear()
    ns = dict(globals(), __file__=str(source), **values)
    exec(compile(tree, str(source), "exec"), ns)
    return SimpleNamespace(**ns)


def test_only_current_session_and_generation_pass_even_if_file_touched(tmp_path):
    observer = SimpleNamespace(directory=lambda: tmp_path, status="running", started_ns=123, worker_tag="123")
    cfg = SimpleNamespace(now_ist=lambda: datetime(2026, 12, 23, 10, 0))
    gateway = definitions("gateway.py", {"evidence", "GATEWAY_BUILD"}, OBSERVER=observer, config=cfg,
                          Response=lambda body=None, status_code=200, **kw: SimpleNamespace(
                              status_code=status_code, body=body, **kw))
    file = tmp_path / "current.json"
    envelope = dict(version=1, build=gateway.GATEWAY_BUILD, day="2026-12-23", at=1798000200,
                    health={}, worker="123")
    def pack(**fields):
        return json.dumps({**envelope, **fields}, separators=(",", ":")).encode("ascii")
    for data in [pack(worker="122"), pack(day="2026-12-22"), pack(build="other"), pack()[:-2], b"{}"]:
        file.write_bytes(data)
        answer = gateway.evidence()
        assert answer.status_code == 503
        assert answer.headers["Cache-Control"] == "no-store"
    file.write_bytes(pack())
    assert gateway.evidence().body == pack()
    observer.status = "stalled"
    assert gateway.evidence().status_code == 503


def test_watchdog_terminates_only_current_pending_pipe_before_any_blocking_log():
    recorder = definitions("evidence_recorder.py", {"Recorder"}).Recorder(Mock())
    old, active = Mock(), Mock()
    old.poll.return_value = active.poll.return_value = None
    recorder.worker = active
    recorder.sent = 1               # 25 Dec (K6-2): eight seconds for a worker that has taken a publication; one that
    recorder.accepted_bytes = 1_000_000   # 2 Jan: more than the pipe holds, so the worker has read
    recorder._pending = old, 1.     # is still starting gets START_LIMIT_S (tests/test_mend_python_25dec.py)
    recorder._check_pipe(90.)
    old.terminate.assert_not_called()
    recorder._pending = active, 1.
    recorder._check_pipe(8.999)
    active.terminate.assert_not_called()
    recorder.log.side_effect = lambda *args: active.terminate.assert_called_once()
    recorder._check_pipe(9.)
    assert recorder.status == "stalled"
    active.wait.assert_called_once()
    recorder.done.set()
    recorder._check_pipe(11.)
    active.terminate.assert_called_once()


# ---- 23 Dec (docs/187): the gateway says why it restarted the observer, and restarts it sooner ----
def test_stall_line_says_how_long_the_write_waited_and_when_the_worker_last_took_one():
    from apex.evidence_recorder import Recorder
    log = Mock()
    r, proc = Recorder(log), Mock()
    proc.poll.return_value = None
    r.worker = proc
    r.sent, r.sent_bytes, r.last_sent, r.spawned = 1200, 150_000, 80., 10.
    r.accepted_bytes = 1200 * 150_000
    r._pending = proc, 81.
    r._check_pipe(88.9)
    log.assert_not_called()                                   # the limit is still eight seconds
    assert Recorder.WRITE_LIMIT_S == 8.0
    r._check_pipe(90.)
    proc.terminate.assert_called_once()
    key, text = log.call_args.args
    assert key == "evidence-stall"
    assert text.startswith("Session observer stopped accepting input. Restarting it. ")
    assert "one write of 150000 bytes waited 9.0 s (limit 8 s)" in text
    assert "last publication accepted 10.0 s ago" in text and "1200 accepted in 80 s since it started" in text


def test_accepted_publications_are_counted_only_when_the_write_completes():
    from apex.evidence_recorder import Recorder
    r, proc = Recorder(Mock()), Mock()
    proc.poll.return_value = None
    assert r.sent == 0 and r.last_sent is None
    assert "no publication accepted yet" in r._account(5.)
    r._send(proc, 2, b"x" * 40, b"y" * 2)
    assert r.sent == 1 and r.sent_bytes == 42 and r.last_sent is not None
    proc.stdin.flush.side_effect = BrokenPipeError
    try:
        r._send(proc, 4, b"z" * 7, None)
    except BrokenPipeError:
        pass
    assert r.sent == 1 and r.sent_bytes == 7 and r._pending is None


def test_restart_waits_five_seconds_after_a_long_run_and_thirty_when_the_worker_keeps_dying():
    from apex.evidence_recorder import Recorder
    r = Recorder(Mock())
    assert r._retry_wait(21_600.) == 5.0 and r._retry_wait(60.) == 5.0
    assert r._retry_wait(59.) == 30.0 and r._retry_wait(0.) == 30.0


def test_observer_counts_pipe_time_towards_poll_interval_without_catchup_burst():
    clock = SimpleNamespace(now=0.)
    timer = SimpleNamespace(monotonic=lambda: clock.now, time=lambda: clock.now)
    r = definitions("evidence_recorder.py", {"Recorder"}, time=timer).Recorder(Mock())
    r.readings = False
    pauses, reads = [], []
    proc = Mock()
    proc.poll.return_value = None
    backup = SimpleNamespace(helper=None, next_check=float("inf"), pending=None)

    def wait(delay):
        pauses.append(round(delay, 6))
        clock.now += delay
        return len(reads) == 4

    def read():
        reads.append(round(clock.now, 6))
        # The final publication is unchanged. It must not be sent twice.
        return [(2, b"a"), (4, b"b"), (6, b"c"), (6, None)][len(reads) - 1]

    def flush():
        clock.now += [.60, .04, .0][r.sent]

    r.done.wait = wait
    proc.stdin.flush.side_effect = flush
    r._poll_while_running(proc, SimpleNamespace(read=read), backup)
    assert reads == [.2, .8, 1., 1.2]
    assert pauses == [.2, 0., .16, .2, .2]
    assert [c.args[0] for c in proc.stdin.write.call_args_list] == [b"2\ta\n", b"4\tb\n", b"6\tc\n"]
    assert r.sent == 3 and r._pending is None


def test_observer_stop_during_slow_poll_prevents_another_read():
    clock = SimpleNamespace(now=0.)
    timer = SimpleNamespace(monotonic=lambda: clock.now)
    r = definitions("evidence_recorder.py", {"Recorder"}, time=timer).Recorder(Mock())
    proc = Mock()
    proc.poll.return_value = None

    def blocked(*args):
        clock.now += 2.
        r.done.set()

    r._poll = Mock(side_effect=blocked)
    r.done.wait = Mock(side_effect=lambda delay: r.done.is_set())
    r._poll_while_running(proc, None, None)
    r._poll.assert_called_once_with(proc, None, None)
    proc.poll.assert_called_once_with()
    assert [c.args[0] for c in r.done.wait.call_args_list] == [.2, 0.]


def test_run_logs_an_observer_that_ended_by_itself_with_its_exit_code(monkeypatch, tmp_path):
    from apex import evidence_recorder as er
    lines, waits = [], []
    r = er.Recorder(lambda key, text: lines.append((key, text)))
    proc = Mock(pid=4321)
    proc.poll.side_effect = [None, 3, 3, 3, 3, 3, 3]             # alive for one poll, then gone with code 3
    monkeypatch.setattr(er.Recorder, "runtime", classmethod(lambda cls: ("node", "Node.js v22")))
    monkeypatch.setattr(er.Recorder, "directory", staticmethod(lambda: tmp_path))
    monkeypatch.setattr(er.Recorder, "observer_env", staticmethod(lambda tag: {}))
    monkeypatch.setattr(er, "StateBlob", lambda: Mock(read=lambda: (0, None)))
    monkeypatch.setattr(er.subprocess, "Popen", lambda *a, **k: proc)

    def wait(seconds):
        waits.append(seconds)
        if seconds >= 5:                                         # the pause before the next worker: stop there
            r.done.set()
        return r.done.is_set()
    monkeypatch.setattr(r.done, "wait", wait)
    r.run()
    keys = [k for k, _ in lines]
    assert keys == ["evidence", "evidence-exit", "evidence-retry"]
    assert lines[0][1] == "Session observer started (process 4321)"
    assert lines[1][1].startswith("Session observer ended by itself, exit code 3; no publication accepted yet")
    assert lines[2][1] == "Session observer interrupted after 0 s. Retrying in 30s" and waits[-1] == 30.0


def test_snapshot_interval_reaches_the_observer_only_when_it_is_not_one_second(monkeypatch):
    from apex.evidence_recorder import Recorder
    assert Recorder.SNAPSHOT_EVERY_S == 1
    assert "APEX_OBSERVER_SNAPSHOT_S" not in Recorder.observer_env("1")
    monkeypatch.setattr(Recorder, "SNAPSHOT_EVERY_S", 5)
    assert Recorder.observer_env("1")["APEX_OBSERVER_SNAPSHOT_S"] == "5"
