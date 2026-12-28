"""Generated option rows and history windows, without an engine session."""
from collections import deque
import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config
from apex.engine_main import Engine
from apex.table import ROW_DTYPE


def sample(n):
    e = Engine.__new__(Engine)
    e.opts = [dict(id=i, key=f"K{i}", strike=100 + i, expiry="2026-12-22") for i in range(n)]
    e.greek = {i: dict(delta=-0.0, iv=12., gamma=.1, theta_min=-.01) for i in range(n)}
    e.stamp = 1_800_000_000_000_000_000
    e.t = SimpleNamespace(now_ns=lambda: e.stamp)
    e.open_epoch = 1_799_999_000.
    e._session_open_epoch = lambda: e.open_epoch
    raw = np.zeros(n, dtype=ROW_DTYPE)
    raw["recv_ns"] = e.stamp - np.arange(n)
    raw["ltt"] = e.open_epoch
    raw["ltp"] = np.arange(n) + 1.
    raw["bid"], raw["ask"] = 2.675, 2.685
    return e, raw


def expected(e, snap):
    result = []
    for it in e.opts:
        i = it["id"]
        g = e.greek.get(i, {})
        r = snap[i]
        rn = int(r["recv_ns"])
        ltt, ltp, b, a = map(float, (r["ltt"], r["ltp"], r["bid"], r["ask"]))
        if not math.isfinite(ltt) or ltt <= 0:
            ltt = None
        age = 9e9 if not rn or (ltt and ltt < e.open_epoch) else (e.stamp - rn) / 1e9
        result.append(dict(id=i, key=it["key"], strike=it["strike"], rr=it.get("rr"),
                           week=it.get("week", 0), expiry=it["expiry"], ltp=ltp if ltp > 0 else None,
                           bid=round(b, 2) if math.isfinite(b) else None,
                           ask=round(a, 2) if math.isfinite(a) else None,
                           delta=g.get("delta"), iv=g.get("iv"), gamma=g.get("gamma"),
                           theta_min=g.get("theta_min"), age=age, ltt=ltt))
    return result


@pytest.mark.parametrize("n", [0, 1, 26, 150])
def test_fresh_rows_and_independent_outputs(n):
    e, raw = sample(n)
    rng = np.random.default_rng(175)
    for step in range(18):
        e.stamp += 1
        if step == 2:
            raw["recv_ns"] = e.stamp + 7
            raw["recv_ns"][1::3] = 0
        if step == 3:
            e.open_epoch += 1
        if step == 4:
            raw["ltt"] = e.open_epoch
        if n and step == 5:
            e.greek[0].update(delta=0., iv=11.5, gamma=.25, theta_min=None)
        if n and step == 6:
            e.opts[0].update(key="replacement", strike=299, rr="PE", week=1, expiry="2026-12-29")
        if step == 7:
            e.opts.reverse()
        if step == 8:
            e.opts = [dict(it) for it in e.opts]
            e.greek = {}
        if step >= 9:
            raw["ltp"] = rng.uniform(-1., 100., n)
            raw["bid"] = rng.uniform(-1., 100., n)
            raw["ask"] = rng.uniform(-1., 100., n)
            raw["ltt"] = np.resize([0., math.nan, math.inf, -1., e.open_epoch], n)
        rows = e.option_rows(raw)
        assert json.dumps(rows) == json.dumps(expected(e, raw))
        for row in rows:
            row.clear()


def test_unchanged_print_and_greeks_preserve_signed_zero_and_nonfinite_quotes():
    e, raw = sample(1)
    for b, a in [(0., -0.), (-0., 0.), (math.inf, math.nan), (-math.inf, .195), (1.005, 2.675)]:
        raw["bid"], raw["ask"] = b, a
        assert json.dumps(e.option_rows(raw)) == json.dumps(expected(e, raw))
    e.greek[0]["delta"] = 0.
    assert math.copysign(1., e.option_rows(raw)[0]["delta"]) == 1.


def test_moving_coverage_boundaries_and_history_replacement():
    e = Engine.__new__(Engine)
    w = config.SPOT_DC_S
    t = 4000.
    e.spot_hist = deque((t-i, 100.+i) for i in range(w, -1, -1))
    e.spot_hist.insert(w, (t-.5, -1000.))
    e.fut_hist = deque((t-i, 100.+i) for i in range(2100, -1, -1))
    for delta in [0., .001, .5, .501, 1., 1.1, 100., 200., 5000.]:
        e.now_s = now = t + delta
        xs = [v for stamp, v in e.spot_hist if now - w <= stamp < now - .5]
        assert e._spot_range() == ((max(xs), min(xs)) if len(xs) >= .8*w else (None, None))
        for secs, full in [(300, False), (900, True), (30, False)]:
            xs = [v for stamp, v in e.fut_hist if stamp >= now-secs]
            assert e._fut_range(now, secs, full) == (max(xs)-min(xs) if len(xs) >= 10 else None)
        old = next((v for stamp, v in e.fut_hist if stamp >= now-1800), None)
        assert e._fut_back(now, 1800, 3000.) == (3000.-old if old is not None else None)
    assert e._fut_range(t, 300) == 300.
    e.fut_hist = deque(e.fut_hist)
    e.fut_hist[-10] = (t-9, 10000.)
    assert e._fut_range(t, 300) == 9900.
    e.fut_hist.clear()
    assert e._fut_range(t, 300) is None
    assert e._fut_back(t, 1800, 3000.) is None
    e.spot_hist = deque([(t-w, 999.), (t, 100.)])
    e.now_s = t
    assert e._spot_range() == (None, None)


def test_history_invalidation_with_unchanged_endpoints():
    e = Engine.__new__(Engine)
    e.now_s = now = 9000.
    w = config.SPOT_DC_S
    e.spot_hist = deque((now-i, 20.) for i in range(w, -1, -1))
    e.fut_hist = deque((now-i, 30.) for i in range(2100, -1, -1))
    assert e._spot_range() == (20., 20.)
    assert e._fut_range(now, 300) == e._fut_range(now, 900, True) == 0.
    e.spot_hist[-11] = (now-10, 200.)
    e.fut_hist[-11] = (now-10, 150.)
    e._hist_cols = None  # cleared by step and restore
    assert e._spot_range() == (200., 20.)
    assert e._fut_range(now, 300) == e._fut_range(now, 900, True) == 120.
    e.fut_hist = deque((now-i, 30.) for i in range(20, -1, -1))
    assert e._fut_range(now, 900, True) is None
    assert e._fut_back(now, 1800, 50.) is None

