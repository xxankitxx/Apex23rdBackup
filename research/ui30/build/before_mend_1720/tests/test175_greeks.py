"""Generated Black-76 and registry edge cases. No feed or engine startup."""
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config, greeks
from apex.engine_main import Engine


@pytest.mark.parametrize("iters", [1, 7, 40])
def test_iv_views_preserve_iteration_results(iters):
    rng = np.random.default_rng(175)
    strikes = np.linspace(23500., 26900., 150)
    calls = np.arange(150) % 2 == 0
    forwards = np.full(150, 25200.)
    times = np.full(150, 4.0 / 365)
    intrinsic = np.maximum(np.where(calls, forwards - strikes, strikes - forwards), 0.)
    prices = intrinsic + rng.uniform(.06, 350, len(strikes))
    prices[0:3] = [np.nan, np.inf, -0.]
    prices[3] = intrinsic[3] + .05
    prices[4] = np.nextafter(intrinsic[4] + .05, np.inf)
    prices[5] = 30000.
    args = prices, forwards, strikes, times, calls
    ref = greeks.implied_vol(prices, forwards[0], strikes, times[0], calls, iters)
    assert np.isnan(ref[:4]).all() and np.isfinite(ref[4:]).all()
    rev = greeks.implied_vol(*(a[::-1].reshape(2, -1) for a in args), iters=iters)
    assert rev.ravel()[::-1].tobytes() == ref.tobytes()

    def unaligned(x):
        a = np.ndarray(x.shape, float, buffer=bytearray(x.nbytes + 1), offset=1)
        a[:] = x
        return a

    values = [unaligned(x) for x in args[:4]]
    assert greeks.implied_vol(*values, calls, iters).tobytes() == ref.tobytes()


def test_greeks_all_columns_match_individual_expressions():
    k = np.linspace(23500., 26900., 150)
    f = np.full_like(k, 25200.0)
    calls = np.arange(len(k)) % 2 == 0
    t = np.linspace(600. / (365 * 86400), 7. / 365, len(k))
    iv = np.linspace(.01, .32, len(k))
    iv[::3] = np.nan
    iv[1::13] = np.inf
    bad = ~np.isfinite(iv)
    s = np.where(bad, .15, iv)
    root = np.sqrt(t)
    d1 = (np.log(f / k) + .5 * s * s * t) / (s * root)
    itm = np.where(calls, f > k, k > f)
    delta = np.where(calls, greeks.ncdf(d1), greeks.ncdf(d1) - 1.)
    pdf = greeks.npdf(d1)
    expected = dict(delta=np.where(bad & itm, np.where(calls, .99, -.99), np.where(bad, np.nan, delta)),
                    theta_min=-(f * pdf * s) / (2 * root) / 365. / 375.,
                    vega=f * pdf * root / 100., gamma=pdf / (f * s * root))
    for key in ("theta_min", "vega", "gamma"):
        expected[key][bad] = np.where(itm[bad], 0., np.nan)
    got = greeks.greeks(f, k, t, iv, calls)
    for key, arr in expected.items():
        assert got[key].tobytes() == arr.tobytes(), key


def test_registry_refresh_and_expiry_boundaries():
    e = Engine.__new__(Engine)
    e.now_dt = datetime(2026, 12, 29, 15, 29, tzinfo=config.IST)
    e.now_s = e.now_dt.timestamp()
    now = int(e.now_s * 1e9)
    e.t = SimpleNamespace(now_ns=lambda: now)
    e._safe = lambda name, fn, default: fn()
    e.reg_version, e.fut_id, e._spot_bad = 1, None, False
    e.w0, e.w1 = "2026-12-29", "2027-01-05"
    e.greek, e.atm_iv_interp = {}, None
    e.opts = [dict(id=i, strike=k, right=r, expiry=exp) for i, (exp, k, r) in enumerate([
        (e.w1, 25250., "put"), (e.w0, 25250., "call"), (e.w0, 25200., "call"),
        (e.w0, 25250., "put"), (e.w0, 25200., "put"), (e.w1, 25250., "call")])]
    prices = np.array([135., 15., 40., 40., 15., 110.])
    rn = np.full(len(prices), now, dtype=np.int64)
    rn[2] -= int(config.IV_LEG_MAX_AGE_S * 1e9)
    e.m = SimpleNamespace(snap=dict(bid=prices - .1, ask=prices + .1, ltp=prices, recv_ns=rn))
    e.compute_greeks(25225., None)
    assert e.fwd == 25225. and e.atm == 25200. and e.atm_iv_interp > 0.
    assert all(row["iv"] is not None for row in e.greek.values())
    expected = greeks.implied_vol(prices, 25225., np.array([o["strike"] for o in e.opts]),
                                  np.array([greeks.years_to_expiry(o["expiry"], e.now_dt) for o in e.opts]),
                                  np.array([o["right"] == "call" for o in e.opts]))
    for i, value in enumerate(expected.tolist()):
        assert e.greek[i]["iv"] == round(value * 100, 2)
    assert e.atm_iv == expected[[2, 4]].mean()

    rn[2] -= 1
    e.m.snap["bid"][1] += 2
    e.m.snap["ask"][1] += 2
    e.compute_greeks(25225., None)
    assert e.greek[2]["iv"] is None and e.greek[2]["delta"] == .99
    assert e.fwd == 25227. and e.atm == 25250.
    e.opts[1]["strike"] = 25300.
    e.reg_version += 1
    e.compute_greeks(25225., None)
    assert e.fwd == 25225. and e.atm == 25200.
    e.opts = [o for o in e.opts if o["expiry"] == e.w0]
    e.opts[0] = dict(e.opts[0], strike=25250.)
    e.compute_greeks(25225., None)
    assert e.fwd == 25227. and e.atm == 25250.
