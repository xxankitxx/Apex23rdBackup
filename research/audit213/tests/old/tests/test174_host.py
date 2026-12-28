"""Generated host samples and launcher doubles. No broker, child processes, ports or shared memory."""
import contextlib
from datetime import datetime, timedelta, timezone
import io
import json
import os
import sys
import threading
from types import SimpleNamespace as NS

import pytest

import apex
from apex import host_perf as hp
import run_apex as app


START = datetime(2026, 12, 22, 10, 27, tzinfo=timezone(timedelta(hours=5, minutes=30)))


def _generate(monkeypatch, tmp_path):
    # The four measured performances have a different minimum and median from frequency.
    rows = iter([(200, 3400, 0), (None, 1200, 4), (120, 2700, 6), (240, 3600, 8),
                 (180, 3000, 2), (None, 1800, 3)])
    powers = iter(["ac", "ac", "battery", None, "ac", None])
    clock = NS(t=34.)

    def wait(seconds):
        assert seconds == 5
        clock.t += seconds
        return clock.t > 64

    def sample():
        perf, mhz, queue = next(rows)
        return dict(dict.fromkeys(hp._PATHS), perf_pct=perf, actual_mhz=mhz, queue=queue)

    monkeypatch.setattr(hp, "_counters", lambda _: contextlib.nullcontext(sample))
    monkeypatch.setattr(hp, "_power", lambda: next(powers))
    monkeypatch.setattr(hp, "time", NS(perf_counter=lambda: clock.t))
    hp.record(NS(wait=wait, is_set=lambda: False), tmp_path, lambda: START + timedelta(seconds=clock.t))
    lines = (tmp_path / "host_perf_2026-12-22.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def test_minute_and_simultaneous_minimum(monkeypatch, tmp_path):
    first, second = _generate(monkeypatch, tmp_path)
    assert first["n"] == 5 and first["monotonic_minute"] == 0
    assert first["first_ist"] == "2026-12-22T10:27:39.000+05:30"
    assert first["last_ist"] == "2026-12-22T10:27:59.000+05:30"
    stats = first["metrics"]
    assert stats["perf_pct"] == dict(n=4, min=120, median=190, max=240)
    assert stats["actual_mhz"] == dict(n=5, min=1200, median=3000, max=3600)
    assert stats["queue"]["min"] == 0 and stats["interval_s"]["median"] == 5
    assert stats["busy_pct"] == dict(n=0, min=None, median=None, max=None)
    assert first["power"] == dict(ac=3, battery=1, unknown=1)
    assert first["at_min_perf"] == dict(dict.fromkeys(hp._PATHS), actual_mhz=2700, perf_pct=120, queue=6,
                                       power="battery", interval_s=5, ist="2026-12-22T10:27:49.000+05:30")
    assert second["n"] == 1 and second["monotonic_minute"] == 1 and second["at_min_perf"] is None
    assert second["metrics"]["actual_mhz"]["min"] == 1800


def test_log_failure_does_not_carry_over(monkeypatch, tmp_path):
    attempts = []

    def write(*args, **kwargs):
        attempts.append(1)
        if len(attempts) == 1:
            raise OSError("full")
        return open(*args, **kwargs)

    monkeypatch.setattr(hp, "open", write, raising=False)
    second, = _generate(monkeypatch, tmp_path)
    assert second["n"] == 1 and second["monotonic_minute"] == 1


def test_skipped_minutes_do_not_create_samples(monkeypatch):
    clock, windows = NS(t=-5), []

    def wait(seconds):
        clock.t += seconds
        if clock.t == 1800:
            clock.t += 120  # Provider or OS stopped making progress for two minutes.
        return clock.t >= 3720

    def append(_, minute, rows):
        windows.append((minute, len(rows), rows[0]["interval_s"]))

    monkeypatch.setattr(hp, "_counters", lambda _: contextlib.nullcontext(lambda: dict.fromkeys(hp._PATHS)))
    monkeypatch.setattr(hp, "_power", lambda: "ac")
    monkeypatch.setattr(hp, "time", NS(perf_counter=lambda: clock.t))
    monkeypatch.setattr(hp, "_append", append)
    hp.record(NS(wait=wait, is_set=lambda: False), "dummy", lambda: START + timedelta(seconds=clock.t))
    assert windows == [(m, 12, 125 if m == 32 else 5) for m in range(62) if m not in (30, 31)]


def test_pdh_priming_optional_values_and_close(monkeypatch):
    paths, calls, stop = [], [], threading.Event()

    def add(query, path, _, handle):
        paths.append(path)
        handle._obj.value = len(paths)
        return int(path == hp._PATHS["limit_pct"])

    def read(handle, flags, _, out):
        assert not stop.is_set()
        assert calls[:2] == ["collect", "collect"] and flags == 0x8200
        name = paths[handle.value - 1]
        assert name != hp._PATHS["limit_pct"]
        out._obj.status = 2 if name == hp._PATHS["actual_mhz"] else 1
        out._obj.value = {hp._PATHS["perf_pct"]: 212., hp._PATHS["busy_pct"]: float("nan"),
                          hp._PATHS["page_faults_s"]: -1., hp._PATHS["pages_input_s"]: float("inf"),
                          hp._PATHS["disk_ms"]: .002}.get(name, 0.)
        return int(name == hp._PATHS["available_mb"])

    def collect(_):
        calls.append("collect")
        if len(calls) == 4:
            stop.set()
        return int(len(calls) == 3)

    dll = NS(PdhOpenQueryW=lambda *_: 0, PdhAddEnglishCounterW=add,
             PdhCollectQueryData=collect, PdhGetFormattedCounterValue=read,
             PdhCloseQuery=lambda _: calls.append("close"))
    monkeypatch.setattr(hp.C, "WinDLL", lambda _: dll, raising=False)
    with hp._counters(stop) as sample:
        row = sample()
        assert row["perf_pct"] == 212 and row["disk_ms"] == 2 and row["queue"] == 0
        missing = ("actual_mhz", "limit_pct", "busy_pct", "available_mb", "page_faults_s", "pages_input_s")
        assert all(row[k] is None for k in missing)
        assert sample() == dict.fromkeys(hp._PATHS)  # Failed collection
        assert sample() == dict.fromkeys(hp._PATHS)  # Shutdown during collection
    assert calls == ["collect"] * 4 + ["close"]
    dll.PdhAddEnglishCounterW = lambda *_: 1 / 0
    with pytest.raises(ZeroDivisionError), hp._counters(threading.Event()):
        pytest.fail("bad provider")
    assert calls[-2:] == ["close", "close"]


@pytest.mark.parametrize("value, expected", [(0, "battery"), (1, "ac"), (255, None)])
def test_power_status(monkeypatch, value, expected):
    def read(pointer):
        pointer._obj.ac = value
        return True

    monkeypatch.setattr(hp.C, "windll", NS(kernel32=NS(GetSystemPowerStatus=read)), raising=False)
    assert hp._power() == expected


@pytest.fixture
def launcher(monkeypatch):
    """Exercise the real supervisor boundary with fake children and an immediate Ctrl+C."""
    events = []
    segment = NS(set=lambda *args: events.append(args), close=lambda: None, unlink=lambda: None)
    config = NS(is_trading_day=lambda _: True, now_ist=lambda: START, LOG_DIR="dummy", PORT=0, HOST="dummy")
    monkeypatch.setattr(apex, "config", config, raising=False)
    monkeypatch.setattr(apex, "feed_breeze", NS(credentials_mtime=lambda _: 0), raising=False)
    monkeypatch.setitem(sys.modules, "apex.table", NS(StateBlob=None, Table=None))
    monkeypatch.setattr(app, "os", NS(environ={}, path=os.path))
    monkeypatch.setattr(app, "sys", NS(platform="win32"))
    monkeypatch.setattr(app, "port_busy", lambda _: False)
    monkeypatch.setattr(app, "create_shared", lambda *_: (segment, segment))
    monkeypatch.setattr(app, "spawn", lambda name, *_: NS(pid=0))
    monkeypatch.setattr(app, "start_helpers", lambda *a, **k: (None, None))
    monkeypatch.setattr(app, "busy_python", lambda _: [])
    monkeypatch.setattr(app, "calendar_warning", lambda *_: "")
    monkeypatch.setattr(app, "open", lambda *a, **k: io.StringIO(), raising=False)
    monkeypatch.setattr(app, "stop_children", lambda *_: events.append("children"))

    def tick(_):
        events.append("tick")
        raise KeyboardInterrupt

    monkeypatch.setattr(app, "time", NS(time_ns=lambda: 0, time=lambda: 0., sleep=tick, strftime=lambda _: ""))

    def launch(mode="live"):
        app.supervise(mode, [], open_browser=False, data_dir="dummy")
        assert events[-2:] == [("stop", 1), "children"]

    return launch


@pytest.mark.parametrize("mode, platform", [("sim", "win32"), ("replay", "win32"), ("live", "linux")])
def test_no_sampler_elsewhere(launcher, monkeypatch, mode, platform):
    monkeypatch.setattr(threading, "Thread", lambda **kw: pytest.fail("unexpected sampler"))
    app.sys.platform = platform
    launcher(mode)


@pytest.mark.parametrize("error", [RuntimeError, KeyboardInterrupt])
def test_partial_start_failure_stops_immediately(launcher, monkeypatch, error):
    events = []

    def start():
        raise error("failed after thread creation")

    def thread(**kw):
        events.append(kw["args"][0])
        return NS(start=start)

    def tick(_):
        assert len(events) == 1 and events[0].is_set()
        raise KeyboardInterrupt

    monkeypatch.setattr(threading, "Thread", thread)
    app.time.sleep = tick
    launcher()
    assert len(events) == 1 and events[0].is_set()


def test_signal_error_cannot_skip_child_shutdown(launcher, monkeypatch):
    def fail():
        raise RuntimeError("diagnostic signal failure")

    monkeypatch.setattr(threading, "Event", lambda: NS(set=fail))
    monkeypatch.setattr(threading, "Thread", lambda **kw: NS(start=lambda: None))
    launcher()


def test_stop_wakes_sampler_and_closes_query(launcher, monkeypatch):
    opened, closed = threading.Event(), threading.Event()
    workers = []

    @contextlib.contextmanager
    def counters(stop):
        workers.append((stop, threading.current_thread()))
        opened.set()
        try:
            yield lambda: pytest.fail("should wake before next sample")
        finally:
            closed.set()

    def tick(_):
        assert opened.wait(2)
        raise KeyboardInterrupt

    monkeypatch.setattr(hp, "_counters", counters)
    app.time.sleep = tick
    try:
        launcher()
        assert closed.wait(2)
        assert len(workers) == 1 and workers[0][0].is_set()
    finally:
        for stop, thread in workers:
            stop.set()
            thread.join(2)
            assert not thread.is_alive()


def test_provider_error_is_local(monkeypatch, capsys):
    def fail(*_):
        raise OSError("provider unavailable")

    monkeypatch.setattr(hp, "_counters", fail)
    app._sample_host(threading.Event(), "dummy", lambda: START)
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("blocked", ["sample", "write"])
def test_stuck_provider_or_disk_cannot_hold_child_cleanup(launcher, monkeypatch, blocked):
    entered, release = threading.Event(), threading.Event()
    workers, writes = [], []
    clock = iter([50, 55, 60])

    def stall():
        workers.append(threading.current_thread())
        entered.set()
        release.wait(2)

    def sample():
        if blocked == "sample":
            stall()
        return dict.fromkeys(hp._PATHS)

    def append(*_):
        writes.append(1)
        stall()

    def tick(_):
        assert entered.wait(2)
        raise KeyboardInterrupt

    app.time.sleep = tick
    monkeypatch.setattr(hp, "_counters", lambda _: contextlib.nullcontext(sample))
    monkeypatch.setattr(hp, "_power", lambda: None)
    monkeypatch.setattr(hp, "_append", append)
    monkeypatch.setattr(hp, "time", NS(perf_counter=lambda: next(clock)))
    monkeypatch.setattr(hp, "SAMPLE_S", .001)
    try:
        launcher()
        worker, = workers
        assert worker.daemon and worker.is_alive() and worker.name == "host-perf"
    finally:
        release.set()
        for worker in workers:
            worker.join(2)
            assert not worker.is_alive()
    assert len(writes) == int(blocked == "write")
