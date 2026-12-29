"""Gateway-only tests. Synthetic values and private arrays. No real table, network or tape."""
from contextlib import closing
import json
import math
import random
from types import SimpleNamespace as NS, coroutine

import numpy as np
import pytest

from tests.test171_ipc import definitions
from tests.test_fast_quotes233 import Table, Sink


def rig(options, blocked=0, clock_gap_ns=0):
    table, sink, sleeps = Table(), Sink(False), []
    tick = NS(t=0.0, ns=10**12)
    sink.query_params = options

    def now():
        tick.ns += clock_gap_ns
        return tick.ns

    @coroutine
    def sleep(seconds):
        sleeps.append(seconds)
        yield

    async def send(data):
        tick.t += blocked
        sink.append(json.loads(data))

    table.now_ns = now
    sink.send_text = send
    table.update(3)
    table.rows["recv_ns"][:3] = tick.ns - 1_234_567
    code = definitions("gateway.py", {"_n", "_ticks_pump"}, np=np, T=table, WebSocket=Sink,
                       config=NS(MAX_ROWS=len(table.rows)), asyncio=NS(sleep=sleep),
                       time=NS(monotonic=lambda: tick.t, time_ns=lambda: tick.ns))
    return table, sink, sleeps, code._ticks_pump(sink)


CLOCK = {"clock": "1"}
FAST = {**CLOCK, "fast": "1"}
LIVE = {**FAST, "cadence": "1"}


@pytest.mark.parametrize("params,send,delay", [
    (LIVE, 0, .004), (LIVE, .0015, .0025), (LIVE, .0025, .0015), (LIVE, .050, .001),
    (FAST, .0025, .004), ({**CLOCK, "cadence": "1"}, .0025, .02),
    ({"fast": "1", "cadence": "1"}, .0025, .02)
])
def test_period_includes_send_and_never_spins_or_changes_legacy_sockets(params, send, delay):
    table, sink, sleeps, pump = rig(params, blocked=send)
    with closing(pump):
        pump.send(None)
        assert sleeps[-1] == pytest.approx(delay)
        assert len(sink) == 1
        assert sink[0]["r"][0][-1] == (1.235 if params == LIVE else 1.2)
        pump.send(None)
        assert sleeps[-1] == pytest.approx(.004 if params in (LIVE, FAST) else .020)
        assert len(sink) == 1  # unchanged row
        table.update(3)
        pump.send(None)
        assert sleeps[-1] == pytest.approx(delay)
        assert len(sink) == 2


def test_descheduled_between_clocks_never_refreshes_old_quotes():
    table, sink, _, pump = rig(LIVE, clock_gap_ns=500_000_000)
    with closing(pump):
        pump.send(None)
    received_ms = table.rows["recv_ns"][0] / 1e6
    sampled_ms = sink[0]["gateway_time_s"] * 1000
    estimated_ms = sampled_ms - sink[0]["r"][0][-1]
    assert estimated_ms <= received_ms+.001
    assert sampled_ms == 10**6


def test_clocked_cadence_blocks_registry_races_and_odd_writes_then_delivers_the_new_row():
    table, sink, _, pump = rig(LIVE)
    table.race = 2
    table.rows["seq"][1] += 1
    with closing(pump):
        pump.send(None)
        assert not sink
        pump.send(None)
        assert sink[0]["v"] == 5 and [r[0] for r in sink[0]["r"]] == [0,2]
        table.rows["ltp"][1] = 101.25
        table.rows["seq"][1] += 1
        table.seq += 1
        pump.send(None)
        assert [(v[0], v[1]) for v in sink[-1]["r"]] == [(1,101.25)]
        table.update(150)
        pump.send(None)
        assert [r[0] for r in sink[-1]["r"]] == list(range(150))
        table.rows["ltp"] = 999
        assert all(r[1] != 999 for r in sink[-1]["r"])


def test_wire_numbers_match_python_round_even_at_cent_edges():
    encode = definitions("gateway.py", {"_n"})._n
    r = random.Random(236)
    prices = [x/100 for x in range(-1200,1201)] + [0.,-0.,1e308,1e-12,2.675,-1.005,1.005]
    prices += [r.uniform(-1e9,1e9) for _ in range(2500)]
    prices += [(r.randint(-50000,50000)+.5)/100 for _ in range(2500)]
    for x in [0., -0., math.inf, -math.inf, math.nan, *prices,
              *(math.nextafter(x,math.inf) for x in prices), *(math.nextafter(x,-math.inf) for x in prices)]:
        expected = round(x,2) if math.isfinite(x) else None
        assert repr(encode(x)) == repr(expected)


if __name__ == "__main__":
    # Diagnostics only. Calls real pump functions on private rows. Measures the
    # handler and a local JSON consumer, not the network, app or browser.
    import ast
    import asyncio
    from pathlib import Path
    import subprocess
    import sys
    import time

    root = Path(__file__).resolve().parents[1]
    ref = "6769ee83aa50e77064617dc89036b2a0f89df501"
    baseline = subprocess.check_output(["git","show",ref+":apex/gateway.py"], cwd=root)
    current = (root / "apex/gateway.py").read_bytes()

    def build(source, table, delay):
        tree = ast.parse(source)
        tree.body = [node for node in tree.body if getattr(node,"name",None) in {
            "_ticks_pump","_dashboard_ticks","_price_timer","_n"}]
        space = dict(time=time, sys=sys, asyncio=NS(sleep=delay), WebSocket=Sink, np=np,
                     T=table, json=json, config=NS(MAX_ROWS=len(table.rows)))
        exec(compile(tree, "gateway.py", "exec"), space)
        return space["_dashboard_ticks"]

    async def trial(source, width, paced):
        durations = []
        tick = 0
        table, sink = Table(), Sink(True)
        sink.query_params["cadence"] = "1"
        rows = table.rows[:width]
        rows["bid"] = np.arange(width)/20+99
        rows["ask"] = rows["bid"]+.25
        rows["bqty"] = 975
        rows["aqty"] = 4000
        rows["ttq"] = 20000
        rows["oi"] = np.arange(width)*10000

        class Done(Exception):
            pass

        async def consume(message):
            packet = json.loads(message)
            durations.append((time.perf_counter_ns()-tick)/1e6)
            assert len(packet["r"]) == width and packet["r"][-1][0] == width-1
            assert packet["r"][-1][1] == table.seq

        async def delay(seconds):
            nonlocal tick
            n = len(durations)
            if n >= (111 if paced else 400):
                raise Done()
            table.update(width)
            # A whole new batch just after each sample. This is an interval
            # probe, not the age distribution of randomly arriving live quotes.
            tick = time.perf_counter_ns()
            if paced:
                await asyncio.sleep(seconds)

        sink.send_text = consume
        try:
            await build(source, table, delay)(sink)
        except Done:
            pass
        # Include the consumer and the scheduling wait in the paced test.
        return durations[11 if paced else 100:]

    async def benchmark():
        print(json.dumps({"reference":ref,"python":sys.version.split()[0],"private_arrays_only":True}))
        for paced in [False,True]:
            for width in [8,150]:
                stats = {"prior":[], "updated":[]}
                for label in ["prior","updated","updated","prior"]:
                    data = await trial(baseline if label=="prior" else current,width,paced)
                    stats[label].extend(data)
                for label, ms in stats.items():
                    print(json.dumps(dict(build=label,width=width,paced=paced,n=len(ms),
                        p50_ms=round(float(np.median(ms)),4),p95_ms=round(float(np.percentile(ms,95)),4),
                        p99_ms=round(float(np.percentile(ms,99)),4),max_ms=round(max(ms),4))),flush=True)
    asyncio.run(benchmark())
