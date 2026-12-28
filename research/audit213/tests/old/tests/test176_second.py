"""Basis references must match full-window calculations after every update."""
import math
import random
from collections import deque
from datetime import datetime

import numpy as np
import pytest

from apex import config
from apex.engine_main import Engine, _BasisWindow, _basis_reference


def _check(history):
    spreads = [b for t, b in history]
    assert _basis_reference(history, upper=True).hex() == sorted(spreads)[len(spreads) // 2].hex()
    assert _basis_reference(history, upper=False).hex() == float(np.median(spreads)).hex()


def test_duplicate_expiry_and_restart():
    rng = random.Random(176)
    history = _BasisWindow()
    reference = deque()
    for i in range(900):
        row = (float(i), rng.choice([0., -0., -0., 3., 3., 3., rng.uniform(-4., 5.)]))
        history.append(row)
        reference.append(row)
        if i in (60, 202, 880):
            history = _BasisWindow(list(history))
        if i >= 99 and i % 4:
            for _ in range(2 if i % 3 == 0 else 1):
                assert history.popleft() == reference.popleft()
        assert list(history) == list(reference)
        _check(history)


@pytest.mark.parametrize("factory", [deque, _BasisWindow])
def test_replacement_and_in_place_mutable_rows(factory):
    history = factory((float(i), float(i)) for i in range(60))
    _check(history)
    history[30] = (30., -1e3)
    _check(history)
    history.clear()
    history.extend((float(i), -float(i)) for i in range(60))
    _check(history)
    history[29] = [29., 123.]
    _check(history)
    history[29][1] = -123.
    _check(history)
    history[2] = (2., float("nan"))
    _check(history)


def test_middle_pair_rounding_and_strict_error_policy():
    for a, b in [(0., -0.), (-0., -0.), (1., math.nextafter(1., 2.)),
                 (math.ulp(0.), 2 * math.ulp(0.)), (1e308, -1e308)]:
        _check(_BasisWindow([(1., a), (2., b)]))
    with np.errstate(over="raise"), pytest.raises(FloatingPointError, match="overflow"):
        _basis_reference(_BasisWindow([(1., 1e308), (2., 1e308)]), upper=False)


def test_guard_and_forward_use_their_own_clock_and_median():
    engines = []
    for factory in (deque, _BasisWindow):
        e = Engine.__new__(Engine)
        e._reset_fwd()
        assert isinstance(e._basis_f, _BasisWindow)
        e.now_dt = datetime(2026, 12, 22, 10, 0, tzinfo=config.IST)
        e._basis_hist = factory()
        e._basis_f = factory()
        e._sp_chg, e._spot_bad = None, ""
        e._spot_age = lambda snap: 0.
        e.ev = lambda *args: None
        engines.append(e)
    for i in range(350):
        now = float(i) + (1800. if i >= 200 else 0.)
        spot = 25000. + i % 13
        for e in engines:
            e.fwd = spot + (i % 11) * 0.25
            e._fwd_t = now
            e._spot_guard(now, spot, spot + (200. if i % 73 == 0 else 20. + i % 4), None)
            e._feed_fwd(now, spot, None)
        a, b = engines
        assert (a._basis_ref, a._basis_med, a._spot_bad) == (b._basis_ref, b._basis_med, b._spot_bad)
        assert list(a._basis_hist) == list(b._basis_hist)
        assert list(a._basis_f) == list(b._basis_f)
        assert a.fspot_hist == b.fspot_hist
        assert a._pb_view_f == b._pb_view_f

@pytest.mark.parametrize("expired", [0, 1, 31, 32, 33, 700, 1800])
def test_gap_retains_inclusive_cutoff_and_fifo_order(expired):
    from apex.engine_main import _expire_basis
    rows = [(float(t), float(100 - t % 6)) for t in range(1800)]
    now = float(expired + 1800)
    if expired + 2 < len(rows):
        # An older row after the cutoff row must stay in the FIFO.
        rows[expired + 2] = (-1., -1000.)
    history = _BasisWindow(rows)
    _expire_basis(history, now)
    assert list(history) == rows[expired:]
    if history:
        _check(history)
    history.append((now, 2.0))
    _check(history)


def test_signed_zero_order_under_equal_expiry():
    history = _BasisWindow((float(i), z) for i, z in enumerate((0., -0., 0., -0.)))
    for i in range(100):
        _check(history)
        history.popleft()
        history.append((float(i + 4), 0. if i % 2 else -0.))

@pytest.mark.parametrize("maxlen", [0, 1, 13, 65])
def test_maxlen_eviction_matches_bounded_deque(maxlen):
    from apex.engine_main import _expire_basis
    indexes = [_BasisWindow(maxlen=maxlen), deque(maxlen=maxlen)]
    for step in range(140):
        for h in indexes:
            if step == 16:
                h.extend((float(i), -0.) for i in range(16))
            if step == 89:
                _expire_basis(h, 1866.)
            h.append((float(step), float(step % 9)))
        actual, expected = indexes
        assert actual.maxlen == expected.maxlen
        assert list(actual) == list(expected)
        if actual:
            _check(actual)
