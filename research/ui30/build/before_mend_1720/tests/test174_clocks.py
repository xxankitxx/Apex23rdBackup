"""Cross-process timing and failure safety. All inputs are generated in memory."""
from datetime import datetime
from types import SimpleNamespace

import pytest

from apex import engine_main as engine
from apex.engine import paper


def test_misaligned_bucket(monkeypatch):
    e = engine.Engine.__new__(engine.Engine)
    e.mode, e.day, e.guard = "live", "2026-12-22", SimpleNamespace()
    clock, out = SimpleNamespace(t=400.), []
    monkeypatch.setattr(engine, "time", SimpleNamespace(perf_counter=lambda: clock.t, monotonic=lambda: clock.t))
    monkeypatch.setattr(engine, "log", lambda *_: None)
    monkeypatch.setattr(paper, "save_status", lambda: {})
    monkeypatch.setattr(paper, "completed_writes", lambda: {"n": 14})
    monkeypatch.setattr(engine, "_append_jsonl", lambda p, r: out.append(r))
    for wall in ("10:27:55.148", "10:28:14.664", "10:28:15.800"):
        e.now_dt = datetime.fromisoformat(e.day + "T" + wall + "+05:30")
        e._ph = {"step:books": .001}
        e._loop_stat(2)
        clock.t += 11.
    assert len(out) == 1 and out[0]["book_commits"]["n"] == 14
    assert out[0]["mkt"] == "10:27" and out[0]["monotonic_minute"] == 6
    assert out[0]["first_ist"] == "2026-12-22T10:27:55.148+05:30"
    assert out[0]["last_ist"] == "2026-12-22T10:28:14.664+05:30"
    assert "book_commits" not in e.perf
    monkeypatch.setattr(paper, "completed_writes", lambda: 1 / 0)
    e._perf_minute(e._lp, True, True)
    assert len(out) == 2 and "book_commits" not in out[1]
    assert out[1]["phase_calls"]["run_books"]["n"] == 1


@pytest.mark.parametrize("stage", range(2, 9))
def test_bad_measurement_does_not_skip_fsync_or_replace(stage, monkeypatch, tmp_path):
    monkeypatch.setenv("APEX_LAUNCH_MODE", "live")
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    w = paper._Saver()
    path = tmp_path / "day.json"
    calls, sync = [], []
    timer = paper.time.perf_counter
    def sample():
        calls.append(1)
        if len(calls) == stage:
            raise ValueError("probe")
        return timer()
    monkeypatch.setattr(paper, "time", SimpleNamespace(perf_counter=sample, monotonic=paper.time.monotonic,
                                                     time=paper.time.time, sleep=paper.time.sleep))
    original = paper.os.fsync
    monkeypatch.setattr(paper.os, "fsync", lambda fd: sync.append(original(fd)))
    assert w.commit(1, str(path), ["{}"], ".tmp.sync")
    assert len(sync) == 1 and path.read_bytes() == b"{}"
    assert w.commits == 1 and w.completed_writes()["n"] == 0

