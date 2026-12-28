"""3 Dec: the index-trust guard started from a fixed 20-pt spread and stored a second only while the index was trusted.
With the new month's future ~100 pts over the index nothing was ever stored, so the index stayed untrusted all session
and the 16 index books (the account's opening-range book among them) never saw a price."""
import datetime as dt
import types
from collections import deque

from apex import config
import apex.engine_main as EM


def _eng():
    o = types.SimpleNamespace(_basis_hist=deque(), _sp_chg=None, _spot_bad="", evs=[])
    o.ev = lambda k, x: o.evs.append(x)
    return o


def _run(o, t0, secs, spot_of, fut_of):
    bad = []
    for k in range(secs):
        t = t0 + k
        o.now_dt = dt.datetime.fromtimestamp(t, config.IST)
        EM.Engine._spot_guard(o, float(t), spot_of(k), fut_of(k), None)
        bad.append(bool(o._spot_bad))
    return bad


T0 = dt.datetime(2026, 12, 3, 9, 15, 0, tzinfo=config.IST).timestamp()


def test_wide_steady_spread_is_trusted_after_the_first_minute():
    o = _eng()
    bad = _run(o, T0, 600, lambda k: 25800.0 + (k % 7), lambda k: 25905.0 + (k % 7) + (k % 3))
    assert all(bad[:55])                      # 105 pts against the starting 20: not trusted yet
    assert not any(bad[70:])                  # the spread seen for a minute becomes the reference
    assert len(o._basis_hist) >= 60           # and valid seconds are stored again


def test_wild_print_after_a_good_start_is_still_rejected():
    o = _eng()
    _run(o, T0, 300, lambda k: 25800.0 + (k % 7), lambda k: 25905.0 + (k % 7))
    bad = _run(o, T0 + 300, 30, lambda k: 26301.0 + (k % 5), lambda k: 25905.0 + (k % 7))
    assert all(bad)


def test_unsteady_spread_does_not_seed_the_reference():
    o = _eng()
    bad = _run(o, T0, 300, lambda k: 25800.0 + (k % 7) + (200.0 if k % 2 else 0.0), lambda k: 25905.0 + (k % 7))
    assert any(bad[100:])                     # half the prints are 200 pts away: no steady spread, no seed
