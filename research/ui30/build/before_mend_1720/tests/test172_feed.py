"""Generated packets only. Exercise the socket callback with no SDK, worker, SHM or files."""
from contextlib import nullcontext
from io import StringIO
import json
import queue
import sys
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest

# config normally creates directories (including a fixed recorder directory) on import.
with patch("os.makedirs"):
    from apex import feed_breeze, feed_core
    from apex.table import CTRL_DTYPE, ROW_DTYPE, Table


EPOCH = 1_800_000_000


def packets(n):
    # Cash and F&O share a token. Each round has distinct prices and five book levels.
    for i in range(n):
        last = 100 + i
        common = ["4.1!42", 100, last, last + 1, 99, 0, last - 1, 10, last + 1, 20, 1, 100]
        tail = [i + 1, 20, 30, 0, 0, 0, 0, EPOCH + i, 98]
        yield common + tail
        yield common[:2] + [last + 10] + common[3:] + [500 + i, 0] + tail
        yield ["4.2!42", EPOCH + i,
               [[last + 9 - j, 10, 1, 0, last + 11 + j, 20, 2, 0] for j in range(5)]]


@pytest.fixture
def stream(monkeypatch):
    table = Table.__new__(Table)
    table.rows = np.zeros(2, dtype=ROW_DTYPE)
    table.ctrl = np.zeros(1, dtype=CTRL_DTYPE)
    table.col = {k: table.rows[k] for k in ROW_DTYPE.names}

    feed = feed_breeze.BreezeFeed.__new__(feed_breeze.BreezeFeed)
    feed.t, feed.lock = table, threading.Lock()
    feed.reg = feed_core.Registry()
    feed.reg.add("spot", "spot", "X", "4.1!42", seg="eq")
    feed.reg.add("future", "future", "X", "4.1!42", seg="fo", depth=True)
    feed.bad_packets, feed._bad_log = 0, 0
    feed.hot = feed_core.HotStats(table)
    # Keep the real bounded queue and enqueue implementation. Defer drain until requested.
    feed.rec = feed_core.Recorder("generated", enabled=False)
    feed.rec.enabled = True
    feed.rec.meta = {"schema": feed_core.SCHEMA}
    feed.rec.th = SimpleNamespace(is_alive=lambda: not feed.rec._stop.is_set())

    socket = type("Socket", (), {})
    sdk = SimpleNamespace(breeze_connect=SimpleNamespace(SocketEventBreeze=socket))
    monkeypatch.setitem(sys.modules, "breeze_connect", sdk)
    monkeypatch.setattr(feed_breeze.config, "FEED_SYNC_DISPATCH", False)
    monkeypatch.setattr(feed_breeze, "log", lambda *_: None)
    clock = SimpleNamespace(time_ns=lambda: clock.now, monotonic=time.monotonic,
                            perf_counter_ns=time.perf_counter_ns)
    monkeypatch.setattr(feed_breeze, "time", clock)
    feed.hook()
    return feed, socket().on_message, clock


def drain(rec, monkeypatch):
    output = StringIO()
    monkeypatch.setattr(feed_core, "gzip", SimpleNamespace(open=lambda *a, **kw: nullcontext(output)))
    rec._stop.set()
    rec._run()
    assert rec.q.empty()
    return [json.loads(line) for line in output.getvalue().splitlines()]


def test_callback_keeps_every_packet_in_order_while_drain_is_deferred(stream, monkeypatch):
    feed, receive, clock = stream
    table = feed.t
    expected = []
    for i, raw in enumerate(packets(512)):
        clock.now = (EPOCH + i // 3) * 10**9 + i
        expected.append(dict(k="p", t=clock.now, d=raw))
        receive(raw)
        assert table.c("msgs") == table.c("gseq") == i + 1
        if i % 3 == 2:
            cash, future = table.snapshot()
            n = i // 3 + 1
            assert cash["ticks"] == n and cash["seq"] == 2 * n
            assert future["ticks"] == 2 * n and future["seq"] == 4 * n
            assert cash["ltp"] == 99 + n and future["ltp"] == 109 + n
            assert cash["recv_ns"] == clock.now - 2
            assert future["recv_ns"] == future["oi_recv_ns"] == clock.now - 1
            assert future["depth_ns"] == clock.now
            assert future["bpx"].tolist() == [108 + n - j for j in range(5)]
            assert future["apx"].tolist() == [110 + n + j for j in range(5)]
    feed._record_health()
    assert table.c("rec_backlog") == len(expected)
    assert table.c("rec_dropped") == table.c("packet_errors") == 0
    lines = drain(feed.rec, monkeypatch)
    assert lines[1:-1] == expected
    assert lines[-1]["d"] == dict(end=1, part=1, dropped=0, lines=len(expected) + 2)
    feed._record_health()
    assert table.c("rec_backlog") == 0


def test_full_queue_counts_refusals_without_stopping_table_updates(stream, monkeypatch):
    feed, receive, clock = stream
    feed.rec.q = queue.Queue(maxsize=2)
    feed.t.set("rec_dropped", 7)
    feed.t.set("packet_errors", 3)
    burst = list(packets(2))
    for i, raw in enumerate(burst):
        clock.now = i + 1
        receive(raw)
    for _ in range(2):  # sampled totals include the previous feed exactly once
        feed._record_health()
        assert feed.t.c("rec_backlog") == 2
        assert feed.t.c("rec_dropped") == 7 + 4
        assert feed.t.c("packet_errors") == 3
    assert feed.t.c("msgs") == feed.t.c("gseq") == len(burst)
    assert feed.t.rows[1]["depth_ns"] == len(burst)
    lines = drain(feed.rec, monkeypatch)
    assert [entry["d"] for entry in lines[1:-1]] == burst[:2]
    assert lines[-1]["d"]["dropped"] == 4


def test_ignored_and_failed_packets_remain_recorded_and_recovery_continues(stream, monkeypatch):
    feed, receive, clock = stream
    quote, future, depth = packets(1)
    unknown = ["4.1!999"] + quote[1:]
    burst = [unknown, quote, future, depth]
    for i, raw in enumerate(burst):
        clock.now = i + 1
        with monkeypatch.context() as p:
            if i == 1:
                def fail(*_):
                    raise ValueError("synthetic parser error")
                p.setattr(feed_breeze, "apply_packet", fail)
            receive(raw)
    feed._record_health()
    assert feed.t.c("rec_dropped") == 0
    assert feed.t.c("packet_errors") == 1
    assert feed.t.c("msgs") == feed.t.c("gseq") == 2
    assert feed.t.rows[1]["depth_ns"] == 4
    assert [line["d"] for line in drain(feed.rec, monkeypatch)[1:-1]] == burst
