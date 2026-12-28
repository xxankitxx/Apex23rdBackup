"""Exact paired image sums and single-update reuse of third-order Greeks."""
from datetime import datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config
from apex.engine import quantview
from apex.quant import greeks_hi as G, passage


@pytest.mark.parametrize("a,b,mu,s", [
    (28.5, 29.25, -0.025, 1.17),
    (15.0, 15.0, 0.0, 1.0),                       # split at the last horizon
    (15.0, np.nextafter(15.0, 0.0).item(), -0.0, 1.0),
    (30.0, 0.001, -0.0, 1.0),
    (0.001, 30.0, -0.001, 1.0),
    (56.0, 79.0, 0.8, 1.0),
    (39.0, 43.0, float("nan"), 0.7),
    (np.float64(19.0), 15.0, 0.03, 0.8),
])
def test_density_matches_independent_nine_image_sums(a, b, mu, s):
    t = passage._DEFAULT_GRID[1]
    width = a + b
    split = width * width / (s * s)
    # Python floats use the paired path when every point is below the split.
    # A copy of the same grid also exercises the single-direction path.
    actual = passage._exit_densities(a, b, width, mu, s, t, split)
    separate = passage._exit_densities(a, b, width, mu, s, t.copy(), split)
    for x, y in zip(actual, separate):
        assert x.tobytes() == y.tobytes()
        assert x.flags.owndata
    assert not np.shares_memory(*actual)
    assert not any(np.shares_memory(x, t) for x in actual)


def test_default_grid_preserves_strict_underflow_and_independent_outputs():
    args = (26.0, 25.0, 0.01, 1.0, passage.HORIZONS)
    with np.errstate(under="raise"), pytest.raises(FloatingPointError, match="underflow"):
        passage.two_barrier(*args)
    up, down, _ = passage.two_barrier(*args)
    original_up, original_down = up.tobytes(), down.tobytes()
    up[:] = np.nan
    assert down.tobytes() == original_down
    down[:] = 0.0
    fresh_up, fresh_down, _ = passage.two_barrier(*args)
    assert (fresh_up.tobytes(), fresh_down.tobytes()) == (original_up, original_down)


def _warm_pair(monkeypatch, tmp_path):
    monkeypatch.setattr(quantview, "PARAMS", tmp_path / "unused.json")
    q = quantview.QuantView()
    eng = SimpleNamespace(
        fwd=23800.0, atm=23800, w0="2026-11-10",
        key={"NIFTY|OPT|2026-11-10|23800|CE": 0, "NIFTY|OPT|2026-11-10|23800|PE": 1},
        greek={0: {"iv": 13.0}, 1: {"iv": 13.0}}, books={}, champion="holder",
        now_dt=datetime(2026, 11, 5, 10, tzinfo=config.IST), now_s=0.0)
    snap = {"bid": [146., 146.], "ask": [148., 148.], "ltp": [147., 147.], "ttq": [100., 100.]}
    for i in range(60):
        q.rv.add(1.0 if i % 2 else -1.0)
    return q, eng, snap


def test_reuse_is_per_side_and_never_crosses_updates(monkeypatch, tmp_path):
    q, eng, snap = _warm_pair(monkeypatch, tmp_path)
    calls = []
    original = G.all_greeks

    def counted(fwd, strike, years, sig, call):
        calls.append((years, sig, call))
        return original(fwd, strike, years, sig, call)

    monkeypatch.setattr(G, "all_greeks", counted)
    q.step(eng, snap)
    v = q.view()
    assert [c[-1] for c in calls] == [True, False]
    assert v["greeks"]["23800CE"]["delta"] > 0 > v["greeks"]["23800PE"]["delta"]
    assert set(v["po"]) == {"CE", "PE"}
    v["greeks"]["23800CE"]["delta"] = 99.0
    eng.greek[0]["iv"] = 16.0
    eng.now_dt += timedelta(seconds=1)
    eng.now_s += 1.0
    q.step(eng, snap)
    assert len(calls) == 4 and calls[2][0] < calls[0][0] and calls[2][1] == 0.16
    assert q.view()["greeks"]["23800CE"]["delta"] < 1
    q.reset()
    q.step(eng, snap)
    assert not q.view()["po"]
    assert len(calls) == 6


@pytest.mark.parametrize("strike,new_iv", [(23800, 26.0), (23850, 13.0), (23800, float("nan"))])
def test_held_leg_rechecks_strike_and_changed_iv(monkeypatch, tmp_path, strike, new_iv):
    q, eng, snap = _warm_pair(monkeypatch, tmp_path)
    eng.books["holder"] = SimpleNamespace(pos={"id": 0, "rr": "CE", "strike": strike})

    def heroes():
        # The view reads IV again after evaluating the ATM premium.
        eng.greek[0]["iv"] = new_iv
        return []

    eng.heroes = heroes
    q.step(eng, snap)
    g = G.all_greeks(eng.fwd, float(strike), G.real_years(eng.w0, eng.now_dt), new_iv / 100, True)
    displayed = q.view()["greeks"]
    assert list(displayed) == [f"{strike}CE"]
    assert displayed[f"{strike}CE"]["vega"] == quantview._f(g["vega"] / 100, 3)
    assert displayed[f"{strike}CE"]["delta"] == quantview._f(g["delta"], 3)

