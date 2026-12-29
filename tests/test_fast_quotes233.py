"""Gateway timing and integrity using a private ndarray and the real quote pump.

python -B -m tests.test_fast_quotes233 measures this host's timer and the
in-memory pump only. No live table, subscriber, exchange or tape is used.
"""
import asyncio
import json
import time
import sys
from contextlib import closing
from types import SimpleNamespace as NS
from types import coroutine

import numpy as np

from apex.table import ROW_DTYPE
from tests.test171_ipc import definitions


class Table:
    def __init__(self):
        self.rows = np.zeros(512, dtype=ROW_DTYPE)
        self.seq, self.version, self.race = 1, 4, False

    def c(self, name):
        if name == "gseq":
            return self.seq
        assert name == "reg_version"
        if self.race:
            self.race -= 1
            if self.race == 0:
                self.version += 1
        return self.version

    def update(self, count):
        self.seq += 1
        self.rows["seq"][:count] += 2
        self.rows["recv_ns"][:count] = time.time_ns()
        self.rows["ltp"][:count] = self.seq

    now_ns = staticmethod(time.time_ns)

    def set(self, key, value):
        assert key == "gateway_hb_ns"


class Sink(list):
    def __init__(self, fast):
        super().__init__()
        self.query_params = {"clock": "1", "fast": str(int(fast))}

    async def send_text(self, data):
        self.append(json.loads(data))


def pump(table, socket, delay, timer=False):
    app = definitions("gateway.py", {"_n", "_ticks_pump", "_price_timer", "_dashboard_ticks"},
                      np=np, T=table, WebSocket=Sink, sys=sys,
                      asyncio=NS(sleep=delay), time=time, config=NS(MAX_ROWS=len(table.rows)))
    return app._dashboard_ticks(socket) if timer else app._ticks_pump(socket)


def test_timer_balanced_on_stop_failure_and_cancellation():
    for fast in [True, False]:
        for error in [None, RuntimeError, asyncio.CancelledError]:
            events = []

            def request():
                events.append("start")
                return lambda n: events.append(("end", n))

            async def run(ws):
                events.append("pump")
                if error:
                    raise error()
            app = definitions("gateway.py", {"_dashboard_ticks"}, WebSocket=Sink,
                              _price_timer=request, _ticks_pump=run)
            try:
                asyncio.run(app._dashboard_ticks(Sink(fast)))
            except (RuntimeError, asyncio.CancelledError) as e:
                assert type(e) is error
            assert events == (["start","pump",("end",1)] if fast else ["pump"])


def test_no_torn_or_mixed_registry_rows_and_fast_request():
    delays = []

    @coroutine
    def clock(seconds):
        delays.append(seconds)
        yield

    table, sink = Table(), Sink(True)
    table.update(2)
    table.rows["seq"][1] += 1
    table.race = 2
    with closing(pump(table, sink, clock)) as step:
        step.send(None)
        assert not sink
        step.send(None)
        assert len(sink) == 1 and sink[0]["v"] == 5 and [r[0] for r in sink[0]["r"]] == [0]
        table.rows["seq"][1] += 1
        table.seq += 1
        step.send(None)
        assert [r[0] for r in sink[-1]["r"]] == [1]
        step.send(None)
        assert len(sink) == 2 and set(delays) == {.004}
        table.version += 1
        table.seq += 1
        step.send(None)
        assert sink[-1]["v"] == 6 and len(sink[-1]["r"]) == 2
    with closing(pump(table, Sink(False), clock)) as step:
        step.send(None)
    assert delays[-1] == .02


def test_150_changed_options_every_poll_order_and_latest_values():
    @coroutine
    def clock(seconds):
        yield

    table, sink = Table(), Sink(True)
    with closing(pump(table, sink, clock)) as step:
        for n in range(100):
            table.update(150)
            step.send(None)
            assert len(sink) == n+1
            assert [(row[0],row[1]) for row in sink[-1]["r"]] == [(i,n+2) for i in range(150)]
        # Two writes between reads collapse to one latest price by design.
        table.update(1)
        table.update(1)
        step.send(None)
        assert len(sink) == 101 and len(sink[-1]["r"]) == 1 and sink[-1]["r"][0][1] == 103


async def measure(fast, timer):
    table, sink = Table(), Sink(fast)
    seen = []
    times = []

    class Finished(Exception):
        pass

    async def clock(seconds):
        if times:
            seen.append((time.perf_counter()-times[-1])*1000)
        if len(seen) >= 100:
            raise Finished
        # Fixed 12 changed rows immediately after the last sample. This
        # measures one entire polling interval including conversion and parsing.
        table.update(12)
        times.append(time.perf_counter())
        await asyncio.sleep(seconds)

    try:
        await pump(table, sink, clock, timer)
    except Finished:
        pass
    assert len(sink) == 100 and all(len(p["r"]) == 12 for p in sink)
    print(dict(fast=fast, timer_requested=timer, count=len(seen), median_ms=round(float(np.median(seen)),3),
               p95_ms=round(float(np.percentile(seen,95)),3), maximum_ms=round(max(seen),3)))


if __name__ == "__main__":
    for fast, timer in ((False,False), (True,False), (True,True)):
        asyncio.run(measure(fast, timer))
