"""Standalone depth sources preserve NumPy reductions in their original dtype."""
import numpy as np
import pytest
from apex.engine.market import Market
from apex.table import ROW_DTYPE


def test_mixed_precision_and_width():
    m = Market()
    sample = np.zeros(m.n, dtype=ROW_DTYPE)
    data = {k: sample[k] for k in sample.dtype.names}
    data["depth_ns"][:] = 1_800_000_000_000_000_000
    data["bq"] = np.tile(np.array([1e9, 1., -1e9], np.float32), (m.n, 1))
    data["ao"] = np.ones((m.n, 7))
    m.push(data, 1_800_000_001.)
    assert np.array_equal(m.sb[:, m.k], np.nansum(data["bq"], axis=1))
    assert np.all(m.sso[:, m.k] == 7)


def test_strict_no_depth_invalid_reduction_preserved():
    m = Market()
    sample = np.zeros(m.n, dtype=ROW_DTYPE)
    sample["aq"][0, :2] = np.inf, -np.inf
    with np.errstate(invalid="raise"), pytest.raises(FloatingPointError):
        m.push(sample, 1_800_000_001.)

