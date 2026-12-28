"""Generated checks of AVWAP dispatch. No worker threads or real data."""
import builtins
from types import SimpleNamespace as NS

import numpy as np
import pytest

from apex import engine_main as em
from apex.engine import moneymap as mm


def test_preload_side_watch_calendar_is_optional_and_code_only(monkeypatch):
    original = builtins.__import__

    def unavailable(name, globals=None, locals=None, fromlist=(), level=0):
        if level and name == "engine.council" and "mem_brk" in (fromlist or ()):
            raise ImportError("calendar")
        return original(name, globals, locals, fromlist, level)

    with monkeypatch.context() as patch:
        patch.setattr(builtins, "__import__", unavailable)
        assert em._preload_avwap_panels() is False
    from apex.engine.council import mem_brk
    monkeypatch.setattr(mem_brk, "block_for", lambda *_: pytest.fail("no nightly data at startup"))
    monkeypatch.setattr(builtins, "open", lambda *_a, **_kw: pytest.fail("unexpected read"))
    assert em._preload_avwap_panels() is True


def day(n, dtype):
    rng = np.random.default_rng(176)
    bid = rng.uniform(.01, 500., (3, n)).astype(dtype)
    ask = bid + rng.uniform(0., 1., (3, n)).astype(dtype)
    oi = rng.uniform(0., 50000., (3, n)).astype(dtype)
    bid[1, ::11] = np.nan
    ask[1, ::7] = np.inf
    bid[1, ::5] = -0.
    ask[1, ::13] = bid[1, ::13] - .01
    oi[1, ::3], oi[1, ::7], oi[1, ::17] = np.nan, -0., np.inf
    col = {(23000 + j // 2 * 50, ("CE", "PE")[j % 2]): int(c)
           for j, c in enumerate(rng.permutation(n))}
    return NS(i=1, t_open=0., col=col, bid=bid, ask=ask, oi=oi, fwd=[90., 100., 110.])


@pytest.mark.parametrize("n", [1, 26, 96, 150])
@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_display_snapshot_matches_both_ordered_reads(monkeypatch, n, dtype):
    d = day(n, dtype)
    d.bid, d.ask, d.oi = (x[:, ::-1] for x in (d.bid, d.ask, d.oi))
    expected = mm.quotes_of(d), mm.oi_of(d)
    for name in ("quotes_of", "oi_of"):
        monkeypatch.setattr(mm, name, lambda *_: pytest.fail("ordinary council matrix should use one pass"))
    actual = mm.snapshot_of(d)
    for before, after in zip(expected, actual):
        assert list(before.items()) == list(after.items())
        assert all(type(x) is float for x in after.values())


def test_display_snapshot_fallback():
    assert mm.snapshot_of(NS(i=-1)) == ({}, {})
    assert mm.snapshot_of(NS(i=0, col={})) == ({}, {})
    d = day(26, np.float32)
    d.col = {(float(k), side): np.int64(c) for (k, side), c in d.col.items()}
    assert mm.snapshot_of(d) == (mm.quotes_of(d), mm.oi_of(d))
    d.oi = d.oi.astype(object)
    assert mm.snapshot_of(d) == (mm.quotes_of(d), mm.oi_of(d))
    del d.oi
    assert mm.snapshot_of(d) == (mm.quotes_of(d), {})


def test_map_freezes_current_row_at_dispatch_and_keeps_busy_gate(monkeypatch):
    d = day(96, np.float32)
    expected = mm.quotes_of(d), mm.oi_of(d)
    called, jobs = [], []
    e = em.Engine.__new__(em.Engine)
    e.day, e.w0, e.mode = "2026-12-21", "2026-12-22", "live"
    e.moneymap = NS(day=e.day, expiry=e.w0, minute=lambda *a: called.append(a))
    e.pressure = NS(oi={"23000": {"call": 8}}, expiry=e.w0, chain_age=.75)
    e._mm_m, e._mm_path = -1, "unused"

    def thread(*, target, name, daemon):
        assert name == "money-map" and daemon
        return NS(start=lambda: jobs.append(target))

    monkeypatch.setattr(em, "threading", NS(Thread=thread))
    e._moneymap_feed(59.99, d, False)
    assert not jobs
    e._moneymap_feed(60., d, False)
    assert len(jobs) == 1 and not called and e._mm_busy
    d.i = 2
    d.bid[1], d.oi[1] = 0., 0.
    e.pressure.chain_age = 1.75
    e._moneymap_feed(120., d, False)
    assert len(jobs) == 1 and e._mm_m == 0
    jobs.pop()()
    assert called == [(0, 100., e.pressure.oi, expected[0], .75, expected[1])]
    assert not e._mm_busy
    e._moneymap_feed(119., d, False)
    assert not jobs
    e._moneymap_feed(120., d, False)
    jobs.pop()()
    assert called[1] == (1, 110., e.pressure.oi, mm.quotes_of(d), 1.75, mm.oi_of(d))
    assert not e._mm_busy
