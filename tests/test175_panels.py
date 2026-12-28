"""Generated AVWAP minute boundaries and worker arithmetic, entirely in memory."""
from types import SimpleNamespace

import numpy as np
import pytest

from apex import greeks
from apex.engine import indicators, moneymap, revisit, sidewatch


@pytest.mark.parametrize("nb", [0, 1, 3, 390])
def test_independent_indicator_columns_include_restart_and_gaps(nb):
    a = np.full(390, np.nan)
    a[:3] = [100., 99., 101.]
    a[379] = 95.
    book = indicators.Book("2026-12-22", [("2026-12-21", a, a, a, a)], capacity=390)
    book.rows[0] = dict(c=102.)
    book.rows[2] = dict(c=103., dv=4.)
    book.oim[2] = np.array([1., 2.])
    cols, offset, levels, _ = book.cols(nb)
    assert offset == 380 and levels["hi_at"] == 2
    assert len(cols["c"]) == nb + offset
    assert np.isnan(cols["dv"][:offset]).all()
    assert np.isnan(cols["act"]).all()
    assert ("oim" in cols) == (nb >= 3)
    cols["dv"][0] = 123.
    cols["h"][0] = 122.
    assert np.isnan(cols["act"][0]) and cols["l"][0] == a[0] == 100.
    if nb >= 3:
        np.testing.assert_equal(cols["c"][offset:offset+3], [102., np.nan, 103.])
        assert cols["dv"][offset+2] == 4.
        book.rows[2]["dv"] = 7.
        assert book.cols(nb)[0]["dv"][offset+2] == 7.
        assert cols["dv"][offset+2] == 4.


@pytest.mark.parametrize("n", [1, 26, 96, 161])
def test_pain_grid_preserves_both_reductions_and_inputs(n):
    rng = np.random.default_rng(n)
    k = np.sort(rng.uniform(22000., 26000., n))
    oi = rng.uniform(0., 1e8, (n, 2))
    oc, op = oi[:, 0], oi[::-1, 1]
    before = oi.copy()
    x = np.arange(k[0], k[-1]+5., 10.)
    expected = ((oc[None, :] * np.maximum(x[:, None]-k[None, :], 0)).sum(1)
                + (op[None, :] * np.maximum(k[None, :]-x[:, None], 0)).sum(1))
    grid, pain = moneymap.pain_curve(k, oc, op)
    assert grid.tobytes() == x.tobytes()
    assert pain.tobytes() == expected.tobytes()
    np.testing.assert_equal(oi, before)


@pytest.mark.parametrize("count", [4, 96, 150])
def test_candle_gate_missing_prices_infinities_and_touch(monkeypatch, count):
    keys = [(25000 + 50*j, "CE") for j in range(count)]
    prev = {key: (100., 1., -1) for key in keys}
    monkeypatch.setattr(sidewatch, "load_prev", lambda *_: (prev, "2026-12-21", None))
    watch = sidewatch.Live("2026-12-22", "2026-12-29")
    px = np.full((1801, count), 110., dtype=np.float32)
    px[:900, :] = 90.
    px[900:1800, 0] = np.nan
    px[900:1800:2, 0] = np.inf
    px[901, 1] = 100.
    px[902, 2] = -np.inf
    px[903, 3] = np.nan
    px[-1] = 1.
    fwd = np.full(1801, 25000.)
    fwd[:100] = np.nan
    day = SimpleNamespace(fwd=fwd, spot=fwd, col=dict(zip(keys, range(count))),
                          ltp=px, avg=np.full_like(px, 100.), ttq=np.ones_like(px))
    watch._candles(day, 1800)
    assert watch.done == 1 and watch.missed == 1
    assert [watch.st[key] for key in keys] == [-1, -1, -1] + [1]*(count-3)
    assert watch.since == {key: 1 for key in keys[3:]}


@pytest.mark.parametrize("call", [True, False])
def test_single_side_prices_are_exact(call):
    rng = np.random.default_rng(175)
    for fwd, k, t, sigma in rng.uniform([20000., 20000., 1e-8, .005], [30000., 30000., .05, 5.], (240, 4)):
        expected = float(greeks.b76_price(fwd, k, t, sigma, call))
        assert revisit._price(fwd, float(k), t, float(sigma), call).hex() == expected.hex()
    with np.errstate(under="raise"):
        with pytest.raises(FloatingPointError):
            revisit._price(20000., 30000., 1e-6, .005, call)


@pytest.mark.parametrize("missing", [False, True])
def test_earlier_votes_match_independent_solves(monkeypatch, missing):
    rng = np.random.default_rng(175)
    m = 50
    spot = rng.uniform(24997., 25001., m+1)
    spot[m-2] = 25020.
    fwd = spot + 12.
    ts = (90000. - 60.*np.arange(m+1))/revisit.YEAR_S
    strikes = np.arange(24900., 25101., 50.)
    calls, puts = rng.uniform(70., 135., (2, m+1, len(strikes)))
    if missing:
        calls[m-5] = np.nan
        puts[m-6] = .5
        fwd[m-7] = np.nan
    args = m, spot, fwd, ts, strikes, calls, puts
    original = greeks.implied_vol
    counts = []

    def counted(p, *args):
        counts.append(len(p))
        return original(p, *args)

    monkeypatch.setattr(greeks, "implied_vol", counted)
    findings = revisit.scan(*args)
    assert findings
    assert max(counts) == (1 if missing else revisit.MAX_REFS)
    monkeypatch.setattr(revisit, "_visit_ivs", lambda m, refs, *_: [None]*len(refs))
    monkeypatch.setattr(revisit, "_price", lambda *args: float(greeks.b76_price(*args)))
    assert findings == revisit.scan(*args)
