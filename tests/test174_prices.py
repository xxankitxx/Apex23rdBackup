"""Generated price checks. Never open a gateway socket or use a shared table."""
import math
import json
from contextlib import closing
from types import SimpleNamespace as NS

import numpy as np
from apex.engine_main import Engine
from apex.table import ROW_DTYPE
from tests.test171_ipc import definitions
from tests.test172_continuity import Frames, pause


def test_rounded_quotes_and_greek_changes_are_independent():
    raw = np.zeros(1, dtype=ROW_DTYPE)
    o = dict(id=0, key="p", strike=25300, expiry="2026-12-22")
    g = {0: {"iv": 12.}}
    e = NS(opts=[o], greek=g, t=NS(now_ns=lambda: 100000000000), _session_open_epoch=lambda: 80)
    prices = [(2.675, 2.685), (2.675, 2.685), (2.675, 2.785), (1.005, 2.785),
              (math.inf, -math.inf), (math.nan, 3.), (0., -0.), (-0., 0.)]
    for i, (b, a) in enumerate(prices * 2):
        raw["recv_ns"], raw["ltt"] = 99 * 10**9 + i, 88 if i != 4 else 77
        raw["bid"], raw["ask"] = b, a
        g[0]["iv"] = i
        row, = Engine.option_rows(e, raw)
        for key, value in (("bid", b), ("ask", a)):
            assert json.dumps(row[key]) == json.dumps(round(value, 2) if math.isfinite(value) else None)
        assert row["age"] == (9e9 if i == 4 else (10**9 - i) / 1e9)
        assert row["iv"] == i
        row.update(bid=0, ask=999, iv=111)


def test_private_gateway_batch_keeps_sequence_fields_rounding_and_no_bad_quote():
    raw = np.zeros(12, dtype=ROW_DTYPE)
    raw["seq"] = np.arange(12)
    raw["recv_ns"] = 10**12 - np.arange(12) * 2010101
    fields = ("ltp", "bid", "ask", "bqty", "aqty", "ttq", "oi")
    for i, k in enumerate(fields):
        raw[k] = np.roll([0., -0., math.inf, -math.inf, math.nan, 2.675, 1.005, 2., .195, .4567, 3., 4.], i)
    table = NS(rows=raw, c=lambda k: 2, now_ns=lambda: 10**12, set=lambda *a: None)
    app = definitions("gateway.py", {"_n", "_ticks_pump"}, np=np, T=table, WebSocket=Frames,
                      asyncio=NS(sleep=pause), time=NS(monotonic=lambda: 1, time_ns=lambda: 10**12),
                      config=NS(MAX_ROWS=len(raw)))
    out = Frames()
    with closing(app._ticks_pump(out)) as step:
        step.send(None)
        step.send(None)
    def display(v):
        return round(float(v), 2) if math.isfinite(v) else None
    expected = [[i, *(display(raw[k][i]) for k in fields), round(i * 2010101 / 1e6, 1)]
                for i in range(2, 12, 2)]
    assert json.dumps(out, allow_nan=False) == json.dumps([{"r": expected, "v": 2}])
    stamped = Frames()
    stamped.query_params = {"clock": "1"}
    with closing(app._ticks_pump(stamped)) as step:
        step.send(None)
        step.send(None)
    assert stamped == [{"r": expected, "v": 2, "gateway_time_s": 1000.0}]

