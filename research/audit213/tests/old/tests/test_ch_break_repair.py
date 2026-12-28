from types import SimpleNamespace
import numpy as np
from apex.engine.council.ch_break import Strategy


def test_forward_filled_gap_blocks_rent_until_complete_window_recovers():
    s = Strategy()
    d = SimpleNamespace(day='2026-11-17', expiry='', fwd_fresh=np.ones(2000, dtype=bool))
    s.fs = np.arange(2000, dtype=float) + 25000
    s._a_reset(d)  # missing expiry must not abort an exit
    s._a_fold(999, d)
    assert s._a_rv(999) is not None
    d.fwd_fresh[1000] = False  # fs remains finite, like the actual engine
    s._a_fold(1959, d)
    assert s._a_rv(1959) is None
    s._a_fold(1960, d)
    assert s._a_rv(1960) is not None


def test_missing_freshness_mask_fails_closed():
    s = Strategy()
    d = SimpleNamespace(day='2026-11-17', expiry='')
    s.fs = np.arange(1200, dtype=float)
    s._a_reset(d)
    s._a_fold(1199, d)
    assert not s._a_seen
    assert not s._a_on(1199, d, 'CE', 1)


def test_live_day_does_not_forward_fill_freshness():
    from apex.engine.council import LiveDay, FIELDS
    d = SimpleNamespace(i=-1, hwl=None, fwd_fresh=np.zeros(10, dtype=bool))
    for field in ('fwd', 'spot', 'fut', 'bnf', 'fin'):
        setattr(d, field, np.full(10, np.nan))
    for field in FIELDS:
        setattr(d, field, np.full((10, 1), np.nan))
    eng = SimpleNamespace(fwd=25000., _fwd_t=100.)
    LiveDay.put(d, 0, eng, {'now_s': 100.}, None, None)
    LiveDay.put(d, 4, eng, {'now_s': 104.}, None, None)
    assert d.fwd[4] == 25000.  # preserve established strategies' price semantics
    assert d.fwd_fresh.tolist()[:5] == [True, False, False, False, False]
    eng._fwd_t = 105.
    LiveDay.put(d, 5, eng, {'now_s': 105., 'blackout': {'on': True}}, None, None)
    assert not d.fwd_fresh[5]
    LiveDay.put(d, 6, eng, {'now_s': 106.}, None, None)
    assert d.fwd_fresh[6]
