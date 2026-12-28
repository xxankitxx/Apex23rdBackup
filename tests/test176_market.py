"""Generated order-book and flow tests for depth, classifications and raw prints."""
import numpy as np
import pytest

from apex import config, table
from apex.engine import flow, market


@pytest.mark.parametrize("n", [1, 150, config.MAX_ROWS])
def test_five_level_sums_match_ordered_reduction_bitwise(monkeypatch, n):
    monkeypatch.setattr(config, "MAX_ROWS", n)
    m = market.Market()
    rng = np.random.default_rng(176)
    rows = np.zeros(n, dtype=table.ROW_DTYPE)
    rows["depth_ns"] = 1
    rows["depth_ns"][3::7] = 0
    rows["bqty"], rows["aqty"] = -0., 17.
    fields = ("bq", "aq", "bo", "ao")
    for i, name in enumerate(fields):
        z = rows[name]
        z[:] = np.ldexp(rng.standard_normal(z.shape), rng.integers(-950, 950, z.shape))
        z[0] = [1e18, 1., -1e18, 3. + i, np.nan]
        z[1::11] = [-0.] * 5
        z[2::11] = [1., np.inf, -np.inf, -0., 2.]
        z[4::11] = [np.nan, 1., 2., 3., 4.]
    rows = rows[::-1]
    rows.flags.writeable = False
    before = rows.tobytes()
    valid = np.isfinite(rows["bq"][:, 0]) & (rows["depth_ns"] > 0)
    old = np.asarray(tuple(rows[name] for name in fields))
    old[np.isnan(old)] = 0.
    with np.errstate(invalid="ignore"):
        expected = old.sum(axis=2)
        m.push(rows, 1.)
    for ring, value, fallback in zip((m.sb, m.ss, m.sbo, m.sso), expected,
                                     (rows["bqty"], rows["aqty"], np.nan, np.nan)):
        assert ring[:, m.k].tobytes() == np.where(valid, value, fallback).tobytes()
    assert before == rows.tobytes()


def test_class_boundaries_in_stacked_rows():
    cut = np.exp([-.5, -.4, -.3, .15])
    v = np.r_[np.nextafter(cut, 0.), cut, np.nextafter(cut, np.inf),
              0., -1., np.nan, np.inf, .5, 2.]
    now = np.tile(v, (4, 1))
    a10 = np.ones_like(now)
    a60 = np.ones_like(now)
    a60[1] = 10.
    a60[2] = np.nan
    a60[3] = np.inf
    consumed = np.full_like(now, .125)
    consumed[0] = np.nextafter(.125, 0.)
    with np.errstate(divide="ignore", invalid="ignore"):
        r10, r60 = np.log(now / a10), np.log(now / a60)
        ok = np.isfinite(r10) & (a10 > 0) & (now > 0)
        expected = np.full(now.shape, flow.UNK)
        expected[ok] = flow.HOLD
        expected[ok & (r10 > .15)] = flow.REFILL
        expected[ok & np.isfinite(r60) & (r60 <= -.30) & (r10 > -.40) & (r10 <= .15)] = flow.DSLOW
        fast = ok & (r10 <= -.40)
        expected[fast] = flow.DFAST
        expected[fast & (r10 <= -.50) & (consumed / (a10 - now) < .25)] = flow.PULL
    actual = flow.Flow._classify_cols(now, a10, a60, consumed)
    np.testing.assert_array_equal(actual, expected, strict=True)


def test_stale_cutoff_is_per_row_and_raw_print_survives_midpoint(monkeypatch):
    monkeypatch.setattr(config, "MAX_ROWS", 4)
    m, f = market.Market(), flow.Flow(4)
    m.mid_rows = [0]
    t = 1_800_000_000
    for i in range(2):
        rows = np.zeros(4, dtype=table.ROW_DTYPE)
        rows["depth_ns"] = [t * 10**9, t * 10**9 - 1_000_000, 0, 1]
        rows["bq"], rows["aq"], rows["bo"], rows["ao"] = 30., 10., 2., 6.
        rows["bqty"], rows["aqty"] = 30., 10.
        rows["tbq"], rows["tsq"] = [1., 0., 20., np.nan], [3., 1., 10., 1.]
        rows["ttq"] = 100 + i
        rows["bid"], rows["ask"], rows["ltp"] = 100., 102., 100. + i * 2.
        m.push(rows, t + i * 3.)
        f.update(m, 3.)
    assert m.snap["ltp"][0] == 101. and m.raw_prints[0] == 102.
    assert f.agg10_b[0] == 1. and f.agg10_s[0] == 0.
    for classes in (f.cls_b, f.cls_s, f.cls_bo, f.cls_so):
        assert classes[0] == classes[3] == flow.HOLD
        assert classes[1] == flow.UNK
    assert f.cls_b[2] == f.cls_s[2] == flow.HOLD
    assert f.cls_bo[2] == f.cls_so[2] == flow.UNK
    np.testing.assert_array_equal(f.imb_q, [.5] * 4)
    np.testing.assert_array_equal(f.imb_o, [-.5, -.5, np.nan, -.5])
    np.testing.assert_array_equal(f.imb_t, [-.5, np.nan, 1. / 3., np.nan])
