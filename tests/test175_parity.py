"""Exceptional prices and snapshots in the per-second council row."""
from decimal import Decimal
from types import SimpleNamespace

import numpy as np
import pytest

from apex.engine import council


@pytest.fixture
def day(monkeypatch):
    monkeypatch.setattr(council, "N_ROWS", 4)
    return council.LiveDay("2026-12-22", "2026-12-22")


def quote(d, **overrides):
    base = dict(id=0, expiry=d.expiry, rr="CE", strike=25100, bid=10., ask=11.,
                ltp=10.50, age=.5, iv=.125)
    return {**base, **overrides}


def put(d, i, rows, snap=None):
    d.put(i, SimpleNamespace(greek={}), {"now_s": d.t_open + i, "options": rows}, d.expiry, snap)


@pytest.mark.parametrize("invalid", [Decimal("NaN"), np.datetime64("NaT")])
def test_missing_price_does_not_abort_other_updates(day, invalid):
    put(day, 0, [quote(day)])
    put(day, 1, [quote(day, ltp=invalid, bid=None, ask=invalid, age=.25, iv=.25)])
    assert day.ltp[1, 0] == day.mid[1, 0] == 10.50
    assert day.ask[1, 0] == 11.
    assert day.age[1, 0] == day.iv[1, 0] == .25


@pytest.mark.parametrize("snap, error", [({"oi": []}, IndexError), ({"oi": [None]}, TypeError),
                                          (np.zeros(0, dtype=[("oi", "f4")]), IndexError)])
def test_incomplete_snapshot_reports_first_failure_before_assigning(day, snap, error):
    with pytest.raises(error):
        put(day, 0, [quote(day)], snap)
    assert day.ids == {0: 0} and day.col == {(25100, "CE"): 0}
    assert all(np.isnan(getattr(day, name)[0, 0]) for name in council.FIELDS)


def test_replaced_columns_are_visible_to_duplicate_contract(day):
    snap = {name: [1., 2.] for name in ("oi", "ttq", "tbq", "tsq", "avg")}

    def updates():
        yield quote(day)
        snap["oi"], snap["avg"] = [10., 20.], [100., 200.]
        yield quote(day, id=1)

    put(day, 0, updates(), snap)
    assert day.oi[0, 0] == 20. and day.avg[0, 0] == 200.
    assert day.ids == {0: 0, 1: 0}

