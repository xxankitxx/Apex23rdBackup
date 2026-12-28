"""Generated engine-window, boundary and append checks, without starting a service."""
import json
import math
from collections import deque
from types import SimpleNamespace as NS

import numpy as np
import pytest

from apex import config
from apex.engine import avwap, edge
from apex.engine.council import c20_9y
from apex.engine_main import Engine


def test_completed_bars_visible_and_restorable_before_close(tmp_path):
    ref, live = [avwap.Live("2026-12-22", t_open=0., prior=[], path=str(tmp_path / name))
                 for name in ("ref", "live")]
    live.keep_open = True
    handle = None
    try:
        for k in range(7):
            for j in [0, 34]:
                t = 60*k + j
                for a in [ref, live]:
                    a.update(t, 25100+t, 100000+t)
            if k:
                if handle is None:
                    handle = live._journal
                assert handle is live._journal
                assert (tmp_path / "live").read_bytes() == (tmp_path / "ref").read_bytes()
                assert len((tmp_path / "live").read_text().splitlines()) == k
                check = avwap.Live(live.day, t_open=0., prior=[], path=live.path)
                assert check._cv == live._base
                assert np.array_equal(check.h[:k], live.h[:k])
        assert not ref._journal
    finally:
        live.close_journal()
        live.close_journal()
    assert handle.closed and live._b == 6 and live.journal_errors == 0


def test_failed_append_recovers_and_never_closes_unfinished_bar(tmp_path, monkeypatch):
    path = tmp_path / "missing" / "bars"
    live = avwap.Live("2026-12-22", t_open=0., prior=[], path=str(path))
    live.keep_open = True
    live.update(1., 25001., 100.)
    live.update(65., 25002., 180.)
    assert live.journal_errors == 1 and live._b == 1 and live._journal is None
    path.parent.mkdir()
    try:
        live.update(121., 25003., 200.)
        assert json.loads(path.read_bytes())["b"] == 1
        assert live._b == 2
    finally:
        live.close_journal()


@pytest.mark.parametrize("length", [60, 61, 300, 301, 901, 1801, 2701])
def test_edge_windows_match_prior_thresholds(length):
    samples = deque((float(i + i//73), 25100 + math.sin(i * .05)) for i in range(length))
    e = NS(impulse=NS(samples=samples))
    for j in range(4):
        result = edge.snapshot(e, {}, None, None)
        n = samples[-1][0]
        xs = [p for t, p in samples if t >= n - 900]
        expected = None
        if length > 60 and len(xs)>300:
            expected = round(float(np.std(np.diff(np.log(np.asarray(xs, dtype=float))))) *
                             math.sqrt(252*22500)*100, 2)
        assert result["rv15"] == expected
        var = edge.var_per_min(samples) if length > 60 else None
        assert result["v_min30"] == (round(var, 3) if var is not None else None)
        samples.append((n + (900 if j==0 else 1), 25200.125))


def test_forward_interval_is_left_closed_and_right_open():
    now = 20000.
    w = config.SPOT_DC_S
    e = Engine.__new__(Engine)
    e.fwd, e._basis_med, e._fwd_t, e._pb_view_f = 100., 10., now, {}
    e._fwd_fresh = lambda t: True
    e.fspot_hist = deque([(now-w-1, 999.)] + [(now-i, 80.+i/w) for i in range(w, 0, -1)] +
                         [(now-.5, -999.), (now, -1000.)])
    v = e._fwd_view(now)
    assert (v["spot_hi"], v["spot_lo"]) == (81., 80.+1/w)


def test_iv_siblings_only_sort_strikes_on_active_computation(monkeypatch):
    iv = np.array([[.14, .16], [.17, .19]])
    D = NS(K=np.array([25000, 25000]), T=[0., 1.], day="day", iv=iv,
           fwd_fresh=True, spot=np.array([25000., 25000.]), fwd=np.array([25001., 25000.]),
           i_at=lambda *a: 0, col={(25000,"CE"):0, (25000,"PE"):1})
    books = [c20_9y._YMixin() for _ in range(5)]
    calls = []
    original = np.unique
    monkeypatch.setattr(np, "unique", lambda x: (calls.append(len(x)), original(x))[1])
    for b in books:
        b._y_reset(D)
    for i in range(2):
        for b in books:
            b._y_upto(i, D)
            assert b._y_last == i and np.array_equal(b._y_avg[:i+1], books[0]._y_avg[:i+1])
    assert calls == [2, 2]

