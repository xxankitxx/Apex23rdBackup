"""Doc 195, agent 21: the Forecast Lab's "what if Nifty moves" table. Constructed quotes only, no data and no engine.

1. An expiring week's options can stand more than 150 points under the month's future (8 Dec 2026). The Lab then took the
   future for the options' own forward and read volatilities of 126 to 286 % from good quotes.
2. The table moved the option's volatility by the Lab's learned drift and response, which made it worse on 46 recorded days."""
from datetime import datetime

import numpy as np
import pytest

from apex import config, greeks
from apex.forecast_lab import core as C

K = np.arange(24500.0, 25501.0, 50.0)
EXP, T0 = "2026-12-08", datetime(2026, 12, 8, 13, 0, tzinfo=config.IST).timestamp()


def lab_at(future, own, iv=0.22, noise=0.0, legs=None):
    """A Lab that has just been handed one set of quotes: options priced on `own`, the future at `future`."""
    lab = C.Lab(seed=3)
    lab._new_day(EXP)
    lab.fm[(lab.n - 1) % C.RING] = future
    T = greeks.years_to_expiry(EXP, datetime.fromtimestamp(T0, config.IST))
    mid = np.c_[C.b76(own, K, T, iv, np.ones(len(K), bool)), C.b76(own, K, T, iv, np.zeros(len(K), bool))]
    mid = np.maximum(mid + noise * np.random.default_rng(1).standard_normal(mid.shape), 0.05)
    og = np.full(mid.shape, 0.5)
    if legs is not None:
        og[legs:] = 99.0                                           # too old to use
    lab._chain(dict(K=K, expiry=EXP, ob=mid - 0.02, oa=mid + 0.02, og=og), T0)
    return lab


@pytest.mark.parametrize("gap", [155.0, 180.0, 202.0, -170.0])
def test_a_future_far_from_the_options_does_not_spoil_their_volatility(gap):
    c = lab_at(25000.0 + gap, 25000.0).chain
    assert abs(c["Fs"] - 25000.0) < 1.0 and abs(c["atm_iv"] - 0.22) < 0.01, (c["Fs"], c["atm_iv"])


@pytest.mark.parametrize("gap", [0.7, 4.3, 115.0, 149.0, -60.0])
def test_nothing_changes_while_the_future_is_within_150_points(gap):
    c = lab_at(25000.0 + gap, 25000.0).chain
    mid = c["mid"]
    assert c["Fs"] == float(greeks.synthetic_forward(K, mid[:, 0], mid[:, 1], 25000.0 + gap)) and c["Fs"] != c["F"]


def test_quotes_that_disagree_or_are_too_few_still_fall_back_to_the_future():
    assert lab_at(25180.0, 25000.0, noise=60.0).chain["Fs"] == 25180.0
    assert lab_at(25180.0, 25000.0, legs=4).chain["Fs"] == 25180.0


def test_the_table_keeps_the_volatility_as_it_is(monkeypatch):
    t = datetime(2026, 11, 11, 11, 0, tzinfo=config.IST).timestamp()
    f, strike, T, iv = 25191.0, 25200.0, 0.015, 0.15
    lab = C.Lab(seed=86)
    lab._new_day("2026-11-11")
    lab.last_t = t
    lab.fpath = dict(t=t, mu=np.zeros(len(C.H)), sd=np.sqrt(np.array(C.H)))
    lab.chain = dict(t=t, T=T, Fs=f, exp="2026-11-17", now=datetime.fromtimestamp(t, config.IST), K=np.array([strike]),
                     mid=np.array([[100., 109.]]), ob=np.array([[99., 108.]]), oa=np.array([[101., 110.]]), iv=np.array([[iv, iv]]),
                     g=C.b76_greeks(f, strike, T, np.array([[iv, iv]]), np.array([[True, False]])))
    lab.iv_beta = -2.0e-4                                          # learned: 0.4 volatility points off for +20 Nifty points
    monkeypatch.setattr(lab, "_candidates", lambda: [(0, 0, "buy"), (0, 1, "buy")])
    lab._simulate(t, f)
    for o, call, mid in zip(lab.last["opts"], (True, False), (100.0, 109.0)):
        w = o["whatif"]
        for cell in w["cells"]:
            for move, (bid, _pct) in zip(w["moves"], cell["row"]):
                want = float(C.b76(f + move, strike, T - cell["h"] / C.SPY, iv, call)) - float(C.b76(f, strike, T, iv, call)) + mid - 1.0
                assert abs(bid - want) <= 0.0101, (o["side"], cell["h"], move, bid, want)
