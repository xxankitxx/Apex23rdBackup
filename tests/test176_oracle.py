"""Independent checks on basis expiry and the warm-checkpoint path."""
from collections import deque
from datetime import datetime
import time

import numpy as np
import pytest

from apex import config, table
from apex.engine import flow, market
from apex.engine_main import Engine, ImpulseWindow, Regime, _BasisWindow, _basis_reference, _expire_basis


def test_malformed_time_after_bulk_expiry_keeps_only_unprocessed_tail():
    rows = [(float(i), float(i % 2)) for i in range(68)] + [(None, 5.), (2000., 3.)]
    window = _BasisWindow(rows)
    with pytest.raises(TypeError):
        _expire_basis(window, 2000.)
    # Doc175 removes each expired sample before attempting the next timestamp.
    assert list(window) == rows[68:]
    assert _basis_reference(window, upper=True) == 5.
    assert _basis_reference(window, upper=False) == 4.


@pytest.mark.parametrize("mixed", [False, True])
def test_forward_basis_checkpoint_restores_samples_and_next_median(tmp_path, monkeypatch, mixed):
    monkeypatch.setattr(config, "PAPER_DIR", str(tmp_path))
    engine = Engine.__new__(Engine)
    engine.now_dt = datetime(2026, 12, 22, 10, tzinfo=config.IST)
    engine.day = engine.now_dt.date()
    engine.now_s = time.time() - 1.
    engine.regime = Regime()
    engine.impulse = ImpulseWindow(config.PB_WINDOW_S)
    engine.fut_hist, engine.spot_hist = deque(), deque()
    engine._day_hi = engine._day_lo = engine.day_state = None
    engine._reset_fwd()
    t = engine.now_s
    samples = [(t - 1800 + i, (-0., 0., 3., 7.)[i % 4]) for i in range(120)]
    if mixed:
        samples[-1] = (samples[-1][0], np.float64(3.))
    engine._basis_f.extend(samples)
    engine._basis_med = float(np.median([v for _, v in samples]))
    engine._save_warm()

    path = engine._warm_path(engine.day)
    stored = engine._read_warm(path)
    assert type(stored["basis_f"]) is list
    assert stored["basis_f"] == samples

    restored = Engine.__new__(Engine)
    restored._reset_fwd()
    restored.mode, restored.day, restored.now_dt = "live", engine.day, engine.now_dt
    restored.ev = lambda *args: None
    restored._spot_bad = ""
    restored._spot_age = lambda snap: 0.
    restored._restore_warm(engine.day)
    assert type(restored._basis_f) is _BasisWindow
    assert [float(v).hex() for _, v in restored._basis_f] == [float(v).hex() for _, v in samples]
    assert restored._basis_med.hex() == engine._basis_med.hex()

    expected = engine._basis_med
    for gap in (32., 33., 34., 77., 120.):
        now = t + gap
        restored._fwd_t, restored.fwd = now, 25001.
        restored._feed_fwd(now, 25000., None)
        samples.append((now, 1.))
        while samples and now - samples[0][0] > 1800:
            samples.pop(0)
        if len(samples) >= 30:
            expected = float(np.median([v for _, v in samples]))
        assert list(restored._basis_f) == samples
        assert restored._basis_med.hex() == expected.hex()
        assert restored._fwd_view(now)["spot"].hex() == (25001. - expected).hex()



def test_order_count_overflow_keeps_quantity_imbalance(monkeypatch):
    monkeypatch.setattr(config, "MAX_ROWS", 3)
    m, f = market.Market(), flow.Flow(3)
    for t in (1., 2.):
        rows = np.zeros(3, dtype=table.ROW_DTYPE)
        rows["depth_ns"] = 1
        rows["bq"], rows["aq"] = 7., 3.
        rows["bo"][:, 0] = rows["ao"][:, 0] = 1e308
        rows["ttq"] = rows["ltp"] = 10.
        m.push(rows, t)
    with np.errstate(over="raise"), pytest.raises(FloatingPointError, match="overflow"):
        f.update(m, 1.)
    # The valid first assignment precedes the error in the order-count sum.
    np.testing.assert_array_equal(f.imb_q, [.4] * 3)
    assert np.isnan(f.imb_o).all()
