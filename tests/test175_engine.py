"""Generated contract, stock and order-flow checks for Doc 175."""
from types import SimpleNamespace

import numpy as np
import pytest

from apex import engine_main, table
from apex.engine import council, domino, flow, market


def test_one_or_two_leg_iv_and_fallback():
    for values in ([.15], [.1455, .1445], [1e-300], [0., -0.], [np.nan], [np.inf],
                   [.13, .14, .135], [np.float32(.14), np.float32(.16)]):
        expected = float(np.mean(values))
        actual = engine_main._strike_iv_mean(values)
        assert type(actual) is float and actual.hex() == expected.hex()


def test_council_duplicate_sparse_rows_and_gaps(monkeypatch):
    monkeypatch.setattr(council, "N_ROWS", 10)
    d = council.LiveDay("2026-12-21", "2026-12-22")
    e = SimpleNamespace(greek={1: {"vega": 0.0}})
    snap = np.zeros(3, dtype=table.ROW_DTYPE)
    snap["oi"][1] = 19
    snap["avg"][1] = 88.
    snap["oi"][2] = np.nan
    a = dict(id=1, expiry=d.expiry, rr="CE", strike=25100, ltp=110.,
             bid=109., ask=112., delta=-.2, gamma=.3, theta_min=-1., age=2.)
    b = dict(a, id=2, age=None, ltp=None, bid=-1., ask=0., delta=np.nan,
             gamma=0., theta_min=0.)
    def put(i, rows, raw):
        d.put(i, e, {"now_s": d.t_open + i, "options": rows}, d.expiry, raw)
    put(0, [a, b], snap)
    assert d.ids[1] == d.ids[2] == 0 and len(d.col) == 1
    assert d.mid[0, 0] == 110.5 and d.ltp[0, 0] == 110.
    assert d.oi[0, 0] == 19 and d.avg[0, 0] == 88.
    assert d.age[0, 0] == np.float32(9e9)
    assert d.theta[0, 0] == d.gamma[0, 0] == d.vega[0, 0] == 0
    assert d.delta[0, 0] == np.float32(-.2)
    put(3, [dict(a, age=0., bid=118., ask=117., ltp=116.)], None)
    assert d.mid[3, 0] == 116. and d.age[3, 0] == 0.
    assert d.avg[3, 0] == 88. and d.mid[2, 0] == 110.5
    put(4, [dict(a, age=np.nan)], snap)
    assert d.age[4, 0] == 0.  # NaN carries the previous value, None above explicitly expires.
    put(5, [], {})


def test_mixed_depth_refill_pull_and_stale():
    a = np.array([np.nan, 0, -1., 10., 120., 80., 45., 50.])
    h = np.full(len(a), 100.)
    consumed = np.array([0., 0., 0., 0., 0., 0., 30., 12.5])
    cls = flow.Flow._classify_cols(a, h, h, consumed)
    assert cls.tolist() == [flow.UNK] * 3 + [flow.PULL, flow.REFILL, flow.HOLD,
                                             flow.DFAST, flow.DFAST]
    assert (flow.Flow._classify_cols(a[:3], h[:3], h[:3], consumed[:3]) == flow.UNK).all()
    assert flow.Flow._classify_cols(h, h, h, consumed).tolist() == [flow.HOLD] * len(h)


def test_ago_tie_and_whole_book_imbalance():
    m = market.Market()
    m.k, m.count, m.now = 2, 3, 15.
    m.t[:3] = [11., 13., 15.]
    assert m.ago(3) == 0
    m.tbq[:2, 0], m.tsq[:2, 0] = [30., 0.], [10., 0.]
    y = m.imb_t_ago(3)
    assert y[0] == .5 and np.isnan(y[1])


@pytest.mark.parametrize("warm", [True, False])
def test_stock_signs_activity_nan_and_scale_order(warm):
    stocks = [dict(key=str(i), kind="eq", wn=float(10 * i), id=i, sym=str(i)) for i in range(1, 5)]
    d = domino.Domino([dict(key="NIFTY|FUT", kind="fut", id=0), *stocks], 5)
    m = market.Market()
    m.count, m.k, m.now = 2, 1, 100.
    m.t[:2] = [85., 100.]
    m.ltp[:5, 0] = [25000., 100., 100., 100., 100.]
    m.ltp[:5, 1] = [25000., 101., 99., 100., np.nan]
    m.ttq[:5, 0] = [1., 1., 1., 1., 1.]
    m.ttq[:5, 1] = [1., 101., 1., 101., 101.]
    d.sig.fill(.1)
    d.vol15_base.fill(1.)
    now = 1797828000.
    if warm:
        d.session_start_s = now - 10000
    d.update(m, now, learn_scales=False)
    x = d.state
    assert x["coverage"] == 60 and x["S_up_nv"] == x["S_up"] == 10/60
    assert x["S_dn_nv"] == 20/60 and x["S_dn"] == (0. if warm else 20/60)
    assert x["tiles"][-1]["m"] is None
    assert [t["sym"] for t in x["tiles"]] == ["1", "2", "3", "4"]


def test_panel_worker_fifo_shutdown_and_failure(monkeypatch):
    import threading

    entered, release = threading.Event(), threading.Event()
    calls, errors = [], []
    monkeypatch.setattr(engine_main, "log", errors.append)

    def write(path, view):
        assert path == "generated"
        calls.append(view)
        if view == 1:
            entered.set()
            assert release.wait(4)
        if view == 2:
            raise OSError("injected")

    writer = engine_main._ShadowWriter(write)
    try:
        writer.submit("generated", 1)
        assert entered.wait(3)
        th = writer.worker
        for i in (2, 3):
            writer.submit("generated", i)
            assert th is writer.worker
    finally:
        release.set()
        writer.close(4)
    assert not th.is_alive()
    assert calls == [1, 2, 3]
    assert len(errors) == 1 and "injected" in errors[0]
    with pytest.raises(RuntimeError, match="closed"):
        writer.submit("generated", 4)
