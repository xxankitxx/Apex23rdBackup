"""Quiet price-socket heartbeat. Private arrays, manual clock, no server."""
from contextlib import closing
from types import SimpleNamespace as NS, coroutine

import numpy as np

from tests.test171_ipc import definitions
from tests.test_fast_quotes233 import Sink, Table


@coroutine
def pause(delay):
    assert 0.001 <= delay <= 0.020
    yield


def setup(options):
    clock = NS(t=100.0)
    table, out = Table(), Sink(True)
    out.query_params = options
    gateway = definitions("gateway.py", {"_ticks_pump", "_n"}, np=np, WebSocket=Sink, T=table,
                          config=NS(MAX_ROWS=len(table.rows)), asyncio=NS(sleep=pause),
                          time=NS(monotonic=lambda: clock.t, time_ns=lambda: int(clock.t * 1e9)))
    return clock, table, out, gateway._ticks_pump(out)


def test_no_quiet_packets_for_legacy_or_unclocked_clients():
    for options in ({}, {"hb": "1"}, {"clock": "1", "fast": "1", "cadence": "1"}):
        clock, _, out, pump = setup(options)
        with closing(pump) as step:
            step.send(None)
            clock.t += 10
            step.send(None)
            assert not out


def test_quiet_heartbeat_once_per_second_only_and_no_change_to_real_rows():
    clock, table, out, pump = setup({"clock": "1", "fast": "1", "cadence": "1", "hb": "1"})
    with closing(pump) as step:
        for clock.t in [100, 100.999, 101, 101.003, 101.999, 102]:
            step.send(None)
        assert out == [{"hb": 1, "gateway_time_s": t} for t in (101, 102)]
        # At the exact deadline, data beats the pulse. Each changed row still
        # occurs once, in order. An idle pulse never resets the sent sequence.
        for t in [103, 104]:
            clock.t = t
            table.update(150)
            step.send(None)
            assert out[-1].keys() == {"v", "gateway_time_s", "r"}
            assert out[-1]["gateway_time_s"] == t
            assert [r[0] for r in out[-1]["r"]] == list(range(150))
        assert len(out) == 4
        clock.t = 104.999
        step.send(None)
        assert len(out) == 4
        clock.t = 105
        step.send(None)
        assert out[-1] == {"hb": 1, "gateway_time_s": 105}
        clock.t += 1
        table.update(1)
        step.send(None)
        assert len(out) == 6
        assert [r[0] for r in out[-1]["r"]] == [0]
