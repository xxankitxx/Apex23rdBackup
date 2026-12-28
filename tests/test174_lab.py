"""Forecast Lab hot loops on generated quotes only."""
import math
from collections import deque
from datetime import datetime

import numpy as np
import pytest

from apex.forecast_lab import core as C


def test_recent_mids_preserve_sampling_phase_across_wrap_and_missing_seconds():
    lab = C.Lab()
    assert lab._fm_since(1200) == []
    lab.n = C.RING + 6
    for i, t in enumerate((0, 3, 4, 5, 6, 7, 8, 10, 12, 13, 15, 16)):
        j = (lab.n - 12 + i) % C.RING
        lab.ft[j] = t
        lab.fm[j] = 25100.0 + i if i not in (4, 7) else np.nan
    for seconds, step in ((12, 1), (12, 3), (10, 2), (6, 5), (0, 1)):
        slots = [i % C.RING for i in range(lab.n - seconds, lab.n, step)]
        expected = [float(lab.fm[j]) for j in slots if lab.ft[j] >= 16 - seconds and np.isfinite(lab.fm[j])]
        assert lab._fm_since(seconds, step) == expected


def test_paired_quotes_preserve_rounding_window_order_and_last_duplicate():
    qa = deque([(0.1, 1), (5.1, 2), (10.1, 3)])
    qb = deque([(0.1, 4), (5.1, 5), (10.1, 6)])
    a, b = C.Lab._paired_quotes(qa, qb, 0.1)
    assert a is qa and b is qb
    qa.extend([(10.12, 7), (7.1, 8), (15.0, 9)])
    qb.extend([(7.09, 10), (20.0, 11)])
    a, b = C.Lab._paired_quotes(qa, qb, 5.1)
    assert a == [(5.1, 2), (7.1, 8), (10.12, 7)]
    assert b == [(5.1, 5), (7.09, 10), (10.1, 6)]
    # Two equal length buffers can contain the same duplicate timestamps.
    a, b = C.Lab._paired_quotes([(1.01, 1), (1.02, 2)], [(1.01, 3), (1.02, 4)], 0)
    assert a == [(1.02, 2)] and b == [(1.02, 4)]


@pytest.mark.parametrize("call", [True, False])
def test_newton_price_and_vega_keep_their_separate_rounding(call):
    f = np.linspace(24931.5, 25122.5, 133)
    k = 25000.0
    t = np.maximum(np.linspace(-0.0001, 0.005, len(f)), 1e-9)
    price = C.b76(f, k, t, 0.141, call)
    price[7:10] = [np.nan, -1.0, 26000.0]
    intr = np.maximum(f - k if call else k - f, 0.0)
    ok = np.isfinite(price) & (price > intr + 1e-6) & (price < (f if call else k))
    sig = np.clip(np.sqrt(2.0 * math.pi / t) * np.where(ok, price, 1.0) / f, 0.02, 2.5)
    for _ in range(8):
        model = C.b76(f, k, t, sig, call)
        d1 = (np.log(f / k) + 0.5 * sig * sig * t) / (sig * np.sqrt(t))
        vega = f * np.exp(-0.5 * d1 * d1) / C.SQ2PI * np.sqrt(t)
        sig = np.clip(sig - (model - price) / np.maximum(vega, 1e-8), 0.01, 3.0)
    err = np.abs(C.b76(f, k, t, sig, call) - price)
    expected = np.where(ok & (err < np.maximum(1e-3 * price, 0.02)), sig, np.nan)
    assert C.Lab._iv_steps(price, f, k, t, call).tobytes() == expected.tobytes()


@pytest.mark.parametrize("count, blocks", [(30, 2), (31, 3), (32, 3)])
def test_minute_blocks_include_six_valid_steps_and_reuse_both_rights(count, blocks):
    lab = C.Lab()
    k = 25000.0
    lab.last_t = 300.0
    lab.chain = {"T": 0.005, "t": lab.last_t}
    stamps = lab.last_t - 5 * np.arange(count - 1, -1, -1)
    f = k + np.sin(stamps / 17)
    for rr in (0, 1):
        prices = C.b76(f, k, 0.005 + (lab.last_t - stamps) / C.SPY, 0.15, rr == 0)
        lab.opt_hist[k, rr] = deque(zip(stamps.tolist(), prices.tolist(), f.tolist()))
    for rr in (1, 0):
        m = lab._measured_decay(k, rr, min_blocks=3)
        assert m["blocks"] == blocks and m["n"] == count - 1
        assert (m["se"] is None) == (blocks < 3)
    lab.opt_hist[k, 1].clear()
    assert lab._measured_decay(k, 0) is None


@pytest.mark.parametrize("minute, second, horizons", [(0, 0, 7), (29, 0, 1), (29, 5, 0)])
def test_simulation_draws_and_horizons_at_close(monkeypatch, minute, second, horizons):
    t = datetime(2026, 11, 11, 15, minute, second, tzinfo=C.config.IST).timestamp()
    f, exp = 25191.0, "2026-11-17"
    lab = C.Lab(seed=86)
    lab._new_day("2026-11-11")
    lab.last_t = t
    lab.fpath = dict(t=t, mu=np.zeros(len(C.H)), sd=np.sqrt(np.array(C.H)))
    lab.chain = dict(t=t, T=0.015, Fs=f, exp=exp, now=datetime.fromtimestamp(t, C.config.IST),
                     K=np.array([25200.0]), mid=np.array([[100., 109.]]), ob=np.array([[99., 108.]]),
                     oa=np.array([[101., 110.]]), iv=np.array([[0.15, 0.15]]),
                     g=C.b76_greeks(f, 25200., 0.015, np.array([[0.15, 0.15]]), np.array([[True, False]])))
    monkeypatch.setattr(lab, "_candidates", lambda: [(0, 0, "buy"), (0, 1, "atm")])
    original = C.b76
    anchors = []

    def price(forward, strike, years, iv, call):
        if np.ndim(years) == 0 and years == lab.chain["T"]:
            anchors.append(call)
        return original(forward, strike, years, iv, call)

    monkeypatch.setattr(C, "b76", price)
    lab._simulate(t, f)
    rng = np.random.default_rng(86)
    if horizons:
        n_grid = 33 if horizons == 7 else 6
        for _ in range(2):
            rng.standard_normal((C.N_PATHS // 2, n_grid))
        assert lab.last["hs"] == list(C.H[:horizons])
        buy, atm = lab.last["opts"]
        assert len(buy["q"]) == len(atm["q"]) == horizons
        assert buy["barrier"] is not None and atm["barrier"] is None
        assert buy["whatif"]["cells"][0]["h"] == 60
        assert anchors == [True, False]
        anchor = 100.0 - float(original(f, 25200.0, 0.015, 0.15, True))
        expected = float(original(f, 25200.0, 0.015 - 60 / C.SPY, 0.15, True)) + anchor
        assert buy["decay_only"][0] == expected
        assert buy["whatif"]["cells"][0]["row"][2][0] == round(expected - 1.0, 2)
    else:
        assert lab.last is None
        assert anchors == []
    assert lab.rng.bit_generator.state == rng.bit_generator.state

