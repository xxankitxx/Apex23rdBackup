"""GEX rebuilds against the original scalar rows, using generated chains only."""
from datetime import datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config, greeks
from apex.engine.gex import GRID_N, GRID_PCT, GexMap
from apex.engine_main import Engine


def _scalar_net(grid, ks, ce, pe, T, iv, F):
    rows = []
    for x in grid:
        gm = greeks.greeks(x, ks, T, iv, np.ones_like(ks, dtype=bool))["gamma"]
        gm = np.nan_to_num(gm, nan=0.0)
        rows.append(float(np.sum(gm * (ce - pe)) * x * x * 0.01))
    return np.array(rows)


def _scalar_pay(ks, ce, pe):
    return np.array([float(np.sum(ce * np.maximum(s - ks, 0))
                           + np.sum(pe * np.maximum(ks - s, 0))) for s in ks])


@pytest.mark.parametrize("n", [6, 7, 25, 40, 41, 64, 65, 129])
def test_all_price_and_payout_rows_are_bit_exact(n):
    rng = np.random.default_rng(173 + n)
    F = 25200.05
    grid = F * (1.0 + np.linspace(-GRID_PCT, GRID_PCT, GRID_N))
    ks = np.linspace(24250, 26150, n)
    ce, pe = rng.uniform(0, 1e6, (2, n))
    iv = rng.uniform(0.011, 0.6, n)
    iv[::9] = np.nan
    T = (600.0 if n % 2 else 604800.0) / (365.0 * 86400)
    args = ks, ce, pe, T, iv, F
    expected = _scalar_net(grid, *args)
    assert GexMap._net_at(grid, *args).tobytes() == expected.tobytes()
    assert GexMap._net_at(grid[0], *args) == expected[0]
    assert GexMap._payoffs(ks, ce, pe).tobytes() == _scalar_pay(ks, ce, pe).tobytes()


class _ScalarMap(GexMap):
    _net_at = staticmethod(_scalar_net)
    _payoffs = staticmethod(_scalar_pay)


def test_engine_updates_match_scalar_maps_and_keep_chain_clock():
    expiry = "2026-12-29"
    now = datetime(2026, 12, 22, 10, tzinfo=config.IST)
    oi = {str(k): {"call": 90000 if k == 25300 else 10000,
                   "put": 90000 if k == 25100 else 10000} for k in range(24200, 26201, 50)}
    opts = [dict(id=i, strike=25200, expiry=expiry) for i in (1, 2)]
    pressure = SimpleNamespace(oi=oi, version=1, expiry=expiry)
    engine = SimpleNamespace(pressure=pressure, w0=expiry, atm_iv=0.13, opts=opts,
                             greek={1: {"iv": 12.2}, 2: {"iv": 13.8}})
    ref, actual = _ScalarMap(), GexMap()
    age = 3 * config.CHAIN_POLL_S + 1
    for version, elapsed, fwd in [(1, 0, None), (1, 1, 25205.), (1, 2, 25205.01),
                                  (1, age, 25260.), (2, age + 1, 25260.)]:
        pressure.version = version
        engine.now_dt = now + timedelta(seconds=elapsed)
        engine.fwd = fwd
        for g in (ref, actual):
            engine.gex = g
            Engine.update_gex(engine, 25200.)
        assert actual.v["ok"] and actual.v["flip"] is not None
        assert vars(actual) == vars(ref)
        assert actual.stale() == (elapsed == age)
        for d in (-1, 1):
            assert actual.advise(d, fwd or 25200.) == ref.advise(d, fwd or 25200.)


def test_equal_exposures_and_tied_payout_choose_first_minimum():
    ks = [25000, 25050, 25100, 25150, 25200, 25250]
    oi = {str(k): dict(call=100, put=100) for k in ks}
    now = datetime(2026, 12, 29, 15, 29, tzinfo=config.IST)
    v = GexMap().compute(oi, "2026-12-29", now, 25125., {}, 0.13)
    assert v["flip"] is None and v["max_pain"] == 25100. and v["regime"] == "MIXED"
