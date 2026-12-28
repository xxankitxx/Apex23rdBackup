"""Writer phase evidence stays separate from trade-state capture and recovery."""
from concurrent.futures import ThreadPoolExecutor
import json
import time
import threading

import pytest
from apex.engine import paper


def writer(monkeypatch):
    monkeypatch.setenv("APEX_LAUNCH_MODE", "live")
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    return paper._Saver()


@pytest.mark.parametrize("data", [b'{"a":1}', bytearray(b'{"a":1}'), ['{"a":', "1}"]])
def test_writer_metrics_and_durability(tmp_path, monkeypatch, data):
    w = writer(monkeypatch)
    called = []
    fsync = paper.os.fsync

    def hold(fd):
        called.append(fd)
        time.sleep(.01)
        fsync(fd)

    monkeypatch.setattr(paper.os, "fsync", hold)
    p = tmp_path / "paper.json"
    assert w.commit(1, str(p), data, ".tmp.sync")
    assert len(called) == 1 and p.read_bytes() == b'{"a":1}'
    stats = w.completed_writes()
    worst = stats["worst_ms"]
    assert stats["n"] == 1 and worst["generation"] == 1 and worst["direct"]
    assert worst["fsync"] >= 8 and worst["total"] >= worst["fsync"]
    assert abs(sum(worst[k] for k in ("open", "write", "flush", "fsync", "close", "lock", "replace"))
               - worst["total"]) < .01
    assert w.completed_writes()["n"] == 0 and not paper._WRITE_CLOCK.record


def test_failed_write_not_counted_superseded_write_does_not_reappear(tmp_path, monkeypatch):
    w = writer(monkeypatch)
    p = tmp_path / "day.json"
    old = paper._write_tmp
    gate, ready = threading.Event(), threading.Event()

    def block(path, chunks, suffix):
        if chunks == ["bad"]:
            raise OSError("fault injection")
        f = old(path, chunks, suffix)
        if suffix == ".tmp":
            ready.set()
            assert gate.wait(8)
        return f

    monkeypatch.setattr(paper, "_write_tmp", block)
    with pytest.raises(OSError):
        w.commit(1, str(p), ["bad"], ".tmp")
    assert not paper._WRITE_CLOCK.record
    assert not p.exists() and w.completed_writes()["n"] == 0
    with ThreadPoolExecutor(1) as th:
        request = th.submit(w.commit, 2, str(p), ["2"], ".tmp")
        try:
            assert ready.wait(5)
            assert w.completed_writes()["n"] == 0
            assert w.commit(3, str(p), ["3"], ".tmp.sync")
        finally:
            gate.set()
        assert request.result(timeout=5)
    sample = w.completed_writes()
    assert sample["n"] == 1 and sample["worst_ms"]["generation"] == 3
    assert w.commits == 1 and p.read_text() == "3" and not (tmp_path / "day.json.tmp").exists()


def test_writer_inactive_off_live_and_when_fast(tmp_path, monkeypatch):
    for mode, fast in (("sim", False), ("live", True)):
        monkeypatch.setenv("APEX_LAUNCH_MODE", mode)
        monkeypatch.setattr(paper.config, "REPLAY_FAST", fast)
        w = paper._Saver()
        assert w.commit(1, str(tmp_path / "day.json"), ["{}"], ".tmp.sync")
        assert w.completed_writes()["n"] == 0


def test_diagnostics_fault_does_not_undo_commit(tmp_path, monkeypatch):
    w = writer(monkeypatch)
    class BrokenTime:
        perf_counter = staticmethod(time.perf_counter)
        monotonic = staticmethod(time.monotonic)

        @staticmethod
        def time():
            raise ValueError("clock")

    monkeypatch.setattr(paper, "time", BrokenTime())
    path = tmp_path / "day.json"
    assert w.commit(1, str(path), ["{}"], ".tmp.sync")
    assert w.commits == 1 and w.completed_writes()["n"] == 0 and json.loads(path.read_bytes()) == {}

