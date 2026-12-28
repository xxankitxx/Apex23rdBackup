"""Drive the real feed callback and both gateway pumps between halves of a state copy."""
from contextlib import closing, nullcontext
import json
import queue
import re
from types import SimpleNamespace, coroutine

import numpy as np
import pytest

from tests.test171_ipc import definitions
from tests.test172_feed import EPOCH, drain, packets, stream
from apex.table import StateBlob, dumps_part


@coroutine
def pause(delay):
    yield  # One poll per send(None), without a loop, sockets or real sleeps.


class Frames(list):
    async def send_text(self, data):
        self.append(json.loads(data))


@pytest.mark.parametrize("interrupt", [False, True])
def test_ticks_and_heartbeats_during_partial_publication(stream, monkeypatch, interrupt):
    feed, receive, clock = stream
    feed.rec.q = queue.Queue(maxsize=4)
    table = feed.t
    burst = iter(packets(3))
    sent = []

    def feed_round(second):
        clock.now = (EPOCH + second) * 10**9
        for _ in range(3):
            raw = next(burst)
            receive(raw)
            sent.append(raw)
        table.set("now_ns", clock.now)
        table.set("feed_hb_ns", clock.now)
        feed._record_health()

    class Buffer(bytearray):
        delay = False

        def __setitem__(self, key, value):
            if self.delay:
                self.delay = False
                mid = len(value) // 2
                super().__setitem__(slice(key.start, key.start + mid), value[:mid])
                # Run the feed and both gateway polls while the publisher is stalled.
                for second in (1, 2):
                    feed_round(second)
                    ticks.send(None)
                    states.send(None)
                    assert len(quotes) == len(public) == second + 1
                    assert [r[1] for r in quotes[-1]["r"]] == [100 + second, 110 + second]
                    assert public[-1] == dict(hb=1, gateway_time_s=EPOCH + second,
                                              engine_age_ms=1000 * second, feed_age_ms=0,
                                              engine_ok_s=EPOCH)
                    assert gateway.latest_state() == first
                if interrupt:
                    raise InterruptedError("partial state copy")
            super().__setitem__(key, value)

    buf = Buffer(4096)
    writer, reader = (StateBlob.__new__(StateBlob) for _ in range(2))
    writer.shm = reader.shm = SimpleNamespace(buf=buf)
    reader._seq = 0
    names = {"_ticks_pump", "_state_pump", "_n", "latest_state", "ages", "with_ages",
             "hb_frame", "LAST_STATE", "LAST_OK", "HB_AFTER_S", "_OK_RE"}
    gateway = definitions(
        "gateway.py", names, re=re, np=np, T=table, B=reader, WebSocket=Frames,
        config=SimpleNamespace(MAX_ROWS=len(table.rows)), asyncio=SimpleNamespace(sleep=pause),
        time=SimpleNamespace(monotonic=lambda: clock.now / 1e9, time_ns=clock.time_ns))
    quotes, public = Frames(), Frames()
    feed_round(0)
    table.set("engine_hb_ns", clock.now)
    writer.write_state(dict(engine_ok_s=EPOCH, spot=100))
    with closing(gateway._ticks_pump(quotes)) as ticks, closing(gateway._state_pump(public)) as states:
        ticks.send(None)
        states.send(None)
        first = gateway.latest_state()
        assert public[0]["spot"] == 100
        buf.delay = True
        with pytest.raises(InterruptedError) if interrupt else nullcontext():
            writer.write_state(dict(engine_ok_s=EPOCH, spot=100), raw={"ideas": dumps_part(["old"])})
        states.send(None)
        assert len(public) == (3 if interrupt else 4)
        if not interrupt:
            assert public[-1]["ideas"] == ["old"]
        # The first publication after recovery must replace the last complete state.
        table.set("engine_hb_ns", clock.now)
        writer.write_state(dict(engine_ok_s=EPOCH + 2, spot=table.snapshot()[0]["ltp"]),
                           raw={"ideas": dumps_part(["new"])})
        states.send(None)
        assert public[-1] == dict(engine_ok_s=EPOCH + 2, spot=102, ideas=["new"],
                                  gateway_time_s=EPOCH + 2, engine_age_ms=0, feed_age_ms=0)
    assert len(quotes) == 3
    assert table.c("msgs") == table.c("gseq") == 9
    assert table.c("rec_dropped") == 5 and table.c("packet_errors") == 0
    assert [line["d"] for line in drain(feed.rec, monkeypatch)[1:-1]] == sent[:4]
