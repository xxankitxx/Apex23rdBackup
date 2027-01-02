"""One optional held ladder in the existing tick packet. Private table, no app or feed."""
from contextlib import closing, contextmanager
import json
from types import SimpleNamespace as NS, coroutine

import numpy as np
import pytest

from tests.test171_ipc import definitions
from tests.test_fast_quotes233 import Table, Sink


NOW = 1_800_000_000_000_000_000


def table_for(count=3):
    t = Table()
    t.now_ns = lambda: NOW
    t.update(count)
    a = t.rows[:count]
    a["recv_ns"] = NOW - 11_000_000
    a["depth_ns"] = NOW - 8_000_000
    a["bid"], a["bqty"], a["ask"], a["aqty"] = 100., 325, 100.25, 65
    for k in range(5):
        a["bpx"][:, k] = 100. - k * .25
        a["apx"][:, k] = 100.25 + k * .25
        a["bq"][:, k] = 325 + k * 65
        a["aq"][:, k] = 65 + k * 65
    return t


@contextmanager
def pump(table, **options):
    ws = Sink(True)
    ws.query_params.update({"cadence": "1", "held": "1", "hb": "1", **options})

    @coroutine
    def receive():
        return (yield)

    @coroutine
    def sleep(seconds):
        yield seconds

    async def send(msg):
        ws.append(json.loads(msg))

    ws.receive, ws.send_text = receive, send
    ns = definitions("gateway.py", {"_until_closed", "_n", "_held_depth", "_ticks_pump"},
                     np=np, T=table, WebSocket=Sink, config=NS(MAX_ROWS=len(table.rows)),
                     asyncio=NS(sleep=sleep), time=NS(monotonic=lambda: 0., time_ns=lambda: NOW))
    with closing(ns._until_closed(ws)) as inbox, closing(ns._ticks_pump(ws)) as out:
        inbox.send(None)

        def select(msg):
            inbox.send({"type": "websocket.receive", "text": msg})

        yield ws, select, lambda: out.send(None)
        with pytest.raises(StopIteration):
            inbox.send({"type": "websocket.disconnect"})


def changed(t, idx):
    t.rows["seq"][idx] += 2
    t.seq += 1


def test_only_one_held_row_and_no_second_message_or_refresh_of_the_other_clock():
    t = table_for(150)
    with pump(t) as (ws, select, deliver), pump(t, held="0") as (normal, legacy, send):
        select("held:4:149")
        legacy("held:4:149")
        assert deliver() == send() == .004
        assert len(ws) == len(normal) == 1
        assert {k: v for k, v in ws[0].items() if k != "held"} == normal[0]
        assert len(ws[0]["r"]) == 150 and all(len(r) == 9 for r in ws[0]["r"])
        first = ws[0]["held"]
        assert first == dict(id=149, quote_s=(NOW-11_000_000)/1e9, depth_s=(NOW-8_000_000)/1e9,
                             bids=[[100, 325], [99.75, 390], [99.50, 455], [99.25, 520], [99., 585]],
                             asks=[[100.25, 65], [100.50, 130], [100.75, 195], [101., 260], [101.25, 325]])
        # Depth packet changes quantity with unchanged quote and unchanged LTP.
        t.rows["depth_ns"][149] = NOW - 2_000_000
        t.rows["bq"][149, 2] = 65
        changed(t, 149)
        deliver()
        assert ws[1]["r"] == [ws[0]["r"][149]]
        assert ws[1]["held"]["quote_s"] == first["quote_s"]
        assert ws[1]["held"]["depth_s"] > first["depth_s"]
        assert ws[1]["held"]["bids"][2][1] == 65 and first["bids"][2][1] == 455
        t.rows["recv_ns"][149] = NOW - 1_000_000
        changed(t, 149)
        deliver()
        assert ws[2]["held"]["quote_s"] > first["quote_s"]
        assert ws[2]["held"]["depth_s"] == ws[1]["held"]["depth_s"]
        select("held:4:12")
        deliver()
        assert len(ws) == 3  # selection is never a request to resend the book
        changed(t, 149)
        deliver()
        assert "held" not in ws[-1]
        changed(t, 12)
        deliver()
        assert ws[-1]["held"]["id"] == 12
        select("held:4:-1")
        changed(t, 12)
        deliver()
        assert "held" not in ws[-1]


def test_registry_change_odd_row_and_socket_isolation():
    t = table_for()
    with pump(t) as (ws, select, deliver), pump(t) as (tab, other, send):
        select("held:4:1")
        other("held:4:2")
        t.rows["seq"][1] += 1
        send()
        deliver()
        assert tab[-1]["held"]["id"] == 2 and "held" not in ws[-1]
        t.rows["seq"][1] += 1
        t.seq += 1
        deliver()
        assert ws[-1]["held"]["id"] == 1
        changed(t, 1)
        t.race = 2  # registry changes during row copy
        deliver()
        assert len(ws) == 2
        deliver()
        assert ws[-1]["v"] == 5 and "held" not in ws[-1]
        select("held:5:1")
        changed(t, 1)
        deliver()
        assert ws[-1]["held"]["id"] == 1


@pytest.mark.parametrize("which", ["held", "clock", "fast", "cadence"])
def test_requires_opt_in(which):
    t = table_for()
    with pump(t, **{which: "0"}) as (ws, select, deliver):
        select("held:4:1")
        deliver()
        assert "held" not in ws[0]


def test_malformed_or_unavailable_selection_cannot_reuse_a_previous_selection():
    t = table_for()
    with pump(t) as (ws, select, deliver):
        for cmd in ["held:4:-2", "held:4:512", "held:5:1", "held:3:1", "held:4:1:2",
                    "held:4:1 ", "held:4:", "held:4:१", "held:4:" + "0"*5000, "held:4:+1"]:
            select("held:4:1")
            select(cmd)
            changed(t, 1)
            deliver()
            assert "held" not in ws[-1]
        select("held:4:0")
        select(None)  # binary message
        changed(t, 0)
        deliver()
        assert ws[-1]["held"]["id"] == 0


@pytest.mark.parametrize("field,level,bad", [
    ("bpx", 1, np.nan), ("apx", 2, np.inf), ("bpx", 1, 100.25), ("apx", 1, 100.25),
    ("apx", 0, 99.75), ("bq", 1, 3.5), ("aq", 1, 0), ("bq", 0, -1), ("apx", 0, 99.999),
    ("bq", 0, 2**53), ("bpx", 4, None), ("bpx", 2, None),
])
def test_corrupt_depth_never_adds_capacity(field, level, bad):
    t = table_for()
    if bad is None:
        t.rows["bpx"][1, level] = t.rows["bq"][1, level] = np.nan
    else:
        t.rows[field][1, level] = bad
    with pump(t) as (ws, select, deliver):
        select("held:4:1")
        deliver()
        held = ws[0]["held"]
        if level == 4 and bad is None:
            assert len(held["bids"]) == 4 and len(held["asks"]) == 5
        else:
            assert held["bids"] == held["asks"] == []
        assert ws[0]["r"][1][2] == 100.


def test_missing_clocks_and_zero_padding():
    t = table_for()
    t.rows["aq"][1, 2:] = t.rows["apx"][1, 2:] = 0
    with pump(t) as (ws, select, deliver):
        select("held:4:1")
        deliver()
        assert ws[0]["held"]["asks"] == [[100.25, 65], [100.5, 130]]
        for col, stamp in [("depth_ns", "depth_s"), ("recv_ns", "quote_s")]:
            t.rows[col][1] = 0
            changed(t, 1)
            deliver()
            assert ws[-1]["held"][stamp] is None and ws[-1]["held"]["bids"] == []
