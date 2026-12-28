"""Packed depth and turnover calculations must preserve every market observation."""
import numpy as np
import pytest

from apex import table, config
from apex.engine import market, flow


@pytest.mark.parametrize("active", [0, 1, 111, config.MAX_ROWS])
def test_depth_sums_are_original_per_row_and_snapshot_unchanged(active):
    m = market.Market()
    m.mid_rows = [0]
    s = np.zeros(m.n, dtype=table.ROW_DTYPE)
    rng = np.random.default_rng(205)
    s["depth_ns"][:active] = 1_800_000_000_000_000_000
    for f in ("bq", "aq", "bo", "ao"):
        z = s[f]
        z[:] = rng.normal(size=z.shape) * 10. ** rng.integers(-14, 14, size=z.shape)
        z[rng.random(z.shape) < .12] = np.nan
        z[0] = [1e16, -1e16, 1., -0., np.nan]
    s["ltp"] = 100.
    s["bid"] = 101.
    s["ask"] = 102.
    s["bqty"], s["aqty"] = 55., 67.
    v = s[::-1] if active == 111 else s
    before = v.tobytes()
    m.push(v, 1_800_000_001.)
    assert v.tobytes() == before
    assert m.raw_prints[0] == 100. and m.ltp[0, m.k] == 101.5
    valid = np.isfinite(v["bq"][:, 0]) & (v["depth_ns"] > 0)
    for f, a, fallback in (("bq", m.sb, v["bqty"]), ("aq", m.ss, v["aqty"]),
                           ("bo", m.sbo, np.nan), ("ao", m.sso, np.nan)):
        expected = np.where(valid, np.nansum(v[f], axis=1), fallback)
        assert np.array_equal(a[:, m.k], expected, equal_nan=True)
        assert np.array_equal(np.signbit(a[:, m.k]), np.signbit(expected))


def test_imbalance_and_signing_unchanged_with_stale_and_missing_depth():
    m = market.Market()
    m.mid_rows = [0]
    obs = flow.Flow(m.n)
    raw = np.zeros(m.n, dtype=table.ROW_DTYPE)
    raw["depth_ns"][:] = 1_800_000_000_000_000_000
    raw["bid"] = 100.
    raw["ask"] = 101.
    raw["ltp"] = 100.
    for field in ("bq", "aq", "bo", "ao"):
        raw[field][:] = 1.
    for i in range(3):
        s = raw.copy()
        s["tbq"][:6] = [-1., 1., 1., np.nan, 100., 1e300]
        s["tsq"][:6] = [1., -1., np.nan, 1., 200., 2e300]
        s["ttq"] = 10. * i
        s["ltp"] = 101. if i == 1 else 100.
        m.push(s, 1_800_000_000.0 + [0., .2, 3.01][i])
        obs.update(m, [.1, .2, 2.81][i])
        if i == 0:
            continue
        a, b = (np.where(s[k] > 0, s[k], np.nan) for k in ("tbq", "tsq"))
        expected = np.where((a + b) > 0, (a - b) / (a + b), np.nan)
        np.testing.assert_array_equal(obs.imb_t, expected, strict=True)
        if i == 1:
            assert obs.agg10_b[0] == 10. and obs.agg10_s[0] == 0.
    assert obs.agg10_s[0] == 10.
    assert all(x[0] == flow.UNK for x in (obs.cls_b, obs.cls_s, obs.cls_bo, obs.cls_so))

