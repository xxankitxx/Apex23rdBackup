"""Detached Forecast Lab seqlock tests. All names and rows are private."""
from multiprocessing import shared_memory
from types import SimpleNamespace
from uuid import uuid4

import numpy as np
import pytest

from apex.forecast_lab import live


@pytest.fixture
def feed(monkeypatch):
    # Never use Table(create=True), which may unlink an existing mapping.
    name = "lab243_" + uuid4().hex
    assert name != live.config.SHM_TABLE
    shm = shared_memory.SharedMemory(name=name, create=True, size=live.TABLE_BYTES)
    readers = []
    sleeps = []

    def attach(**kwargs):
        assert kwargs["name"] == name and not kwargs.get("create")
        reader = shared_memory.SharedMemory(**kwargs)
        readers.append(reader)
        return reader

    def publish():
        # Only the test owns the writer. The arrays are independent of the map.
        shm.buf[:ctrl.nbytes] = ctrl.tobytes()
        shm.buf[live.CTRL_BYTES:live.TABLE_BYTES] = rows.tobytes()

    try:
        monkeypatch.setattr(live, "shared_memory", SimpleNamespace(SharedMemory=attach))
        monkeypatch.setattr(live, "time", SimpleNamespace(sleep=sleeps.append))
        ctrl = np.zeros(1, dtype=live.CTRL_DTYPE)
        ctrl["magic"], ctrl["now_ns"] = live.MAGIC, 10**12
        rows = np.zeros(live.config.MAX_ROWS, dtype=live.ROW_DTYPE)
        rows["seq"], rows["recv_ns"], rows["depth_ns"] = 2, 10**12, 10**12
        rows["ltp"] = np.arange(len(rows)) + 120.
        rows["bid"], rows["ask"], rows["ttq"] = rows["ltp"] - .5, rows["ltp"] + .5, 920
        rows["bq"], rows["aq"] = np.arange(5) + 8, np.arange(5) + 2
        rows["oi_recv_ns"] = 10**12 - 10
        publish()
        yield SimpleNamespace(name=name, ctrl=ctrl, rows=rows, publish=publish, shm=shm,
                              readers=readers, sleeps=sleeps)
    finally:
        shm.close()
        shm.unlink()
    assert readers and all(r.buf is None for r in readers)
    with pytest.raises(FileNotFoundError):
        shared_memory.SharedMemory(name=name)


def read(feed):
    (ctrl, rows), why = live.read_table(feed.name)
    assert why is None and feed.readers[-1].buf is None
    return ctrl, rows


def test_stable_copy_is_private_and_releases_mapping(feed):
    before = bytes(feed.shm.buf)
    ctrl, rows = read(feed)
    assert rows.tobytes() == feed.rows.tobytes()
    assert not feed.sleeps and bytes(feed.shm.buf) == before
    rows["ltp"][3], ctrl["stop"] = 999, 1
    assert bytes(feed.shm.buf) == before
    feed.ctrl["stop"] = 1
    feed.publish()
    assert live.read_table(feed.name) == (None, "trading system is stopping")
    assert feed.readers[-1].buf is None


def test_refused_or_failed_copy_releases_mapping_for_next_reader(feed, monkeypatch):
    feed.ctrl["magic"] = 0
    feed.publish()
    assert live.read_table(feed.name) == (None, "shared table not initialised yet")
    assert feed.readers[-1].buf is None
    feed.ctrl["magic"] = live.MAGIC
    feed.publish()

    def fail(_):
        raise MemoryError("injected copy failure")

    with monkeypatch.context() as m:
        m.setattr(live, "copy_rows", fail)
        with pytest.raises(MemoryError, match="injected"):
            live.read_table(feed.name)
    assert feed.readers[-1].buf is None
    assert read(feed)[1].tobytes() == feed.rows.tobytes()


def test_odd_rows_unavailable_after_five_retries_and_recover(feed):
    feed.rows["seq"][[1, 4]] = 3
    feed.publish()
    _, rows = read(feed)
    assert feed.sleeps == [0] * 5
    wanted = feed.rows.copy()
    wanted[[1, 4]] = np.zeros((), dtype=live.ROW_DTYPE)
    wanted["ttq"][[1, 4]] = np.nan
    assert rows.tobytes() == wanted.tobytes()
    chain = SimpleNamespace(fut=1, ids=np.array([[3, 4]]), hw_ids=[], hw_w=[], hw_bank=[],
                            hw_syms=[], K=np.array([100]), expiry="2026-12-31")
    inp = live.build_inp(rows, chain, 10**12)
    assert np.isinf(inp["fage"]) and np.isnan(inp["fb"]) and np.isnan(inp["fa"])
    assert inp["og"][0, 0] == 0 and np.isinf(inp["og"][0, 1])
    feed.rows["seq"][[1, 4]] = 4
    feed.publish()
    assert read(feed)[1].tobytes() == feed.rows.tobytes()
    assert feed.sleeps == [0] * 5


def test_commit_during_copy_and_last_retry_keeps_other_rows(feed, monkeypatch):
    feed.rows["seq"][[1, 2]] = 3
    feed.publish()
    copy = live.copy_rows

    def race(source):
        result = copy(source)
        # Even at both reads, but changed inside the copy.
        feed.rows["seq"][3], feed.rows["ltp"][3] = 4, 324
        feed.publish()
        return result

    def retry(delay):
        feed.sleeps.append(delay)
        if len(feed.sleeps) == 5:
            feed.rows["seq"][1], feed.rows["ltp"][1] = 4, 222
            feed.publish()

    monkeypatch.setattr(live, "copy_rows", race)
    monkeypatch.setattr(live.time, "sleep", retry)
    _, rows = read(feed)
    assert feed.sleeps == [0] * 5
    assert rows["ltp"][1] == 222 and rows["ltp"][3] == 324
    assert rows["recv_ns"][2] == 0 and np.isnan(rows["ttq"][2])
    assert rows[4:].tobytes() == feed.rows[4:].tobytes()
