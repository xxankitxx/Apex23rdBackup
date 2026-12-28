"""Bitwise checks for the scalar inversion, image series and smile grid."""
import math

import numpy as np
import pytest

from apex.quant import greeks_hi as G, passage, svi


def _scalar_price(x, k, t, sig, call):
    st = max(sig, 1e-4) * math.sqrt(max(t, G.T_MIN))
    d = (math.log(x / k) + 0.5 * st * st) / st
    price = (x * 0.5 * math.erfc(-d / math.sqrt(2.0))
             - k * 0.5 * math.erfc(-(d - st) / math.sqrt(2.0)))
    return price if call else price - (x - k)


@pytest.mark.parametrize("call", [False, True])
@pytest.mark.parametrize("t,sig", [(0., 0.), (G.T_MIN, 0.14), (5. / 365, 0.13)])
def test_inverse_preserves_every_newton_or_bisection_step(call, t, sig):
    k = 23800.
    for start, end in ((19040., 28560.), (23700., 24100.)):
        for level in (start, start + 90., 23800.123, end):
            target = _scalar_price(level, k, t, sig, call)
            assert G.price_s(level, k, t, sig, call).hex() == target.hex()
            lo, hi = start, end
            x = 0.5 * (lo + hi)
            for steps in range(61):
                actual = G.forward_for_premium(target, k, t, sig, call, start, end, iters=steps)
                assert actual.hex() == x.hex()
                err = _scalar_price(x, k, t, sig, call) - target
                if abs(err) < 1e-7:
                    break
                if (err < 0) == call:
                    lo = x
                else:
                    hi = x
                d = G.delta_s(x, k, t, sig, call)
                nxt = x - err / d if abs(d) > 1e-9 else 0.5 * (lo + hi)
                x = nxt if lo < nxt < hi else 0.5 * (lo + hi)
                if hi - lo < 1e-6:
                    break
            assert G.forward_for_premium(target, k, t, sig, call, start, end).hex() == x.hex()


def test_image_density_keeps_subnormals_and_signed_zero():
    # Put the central image either side of exp's last nonzero binary64 values.
    a, b = 1., 1.25
    t = 0.5 / np.linspace(748., 701., 513)
    got = passage._exit_densities(a, b, a + b, 0., 1., t, (a + b) ** 2)
    for density, c in zip(got, (a, b)):
        x = c + 2. * np.arange(-4, 5)[None, :] * (a + b)
        expected = ((x / (math.sqrt(2. * math.pi) * t[:, None] ** 1.5))
                    * np.exp(-(x * x) / (2. * t[:, None]))).sum(axis=1)
        assert density.tobytes() == expected.tobytes()
    assert 0 < np.count_nonzero(got[0]) < len(t)


def test_image_density_honors_strict_underflow_mode():
    with np.errstate(under="raise"), pytest.raises(FloatingPointError, match="underflow"):
        passage._exit_densities(10., 15., 25., 0., 1., np.array([0.001]), 625.)


@pytest.mark.parametrize("n", [5, 8, 13, 14, 31])
def test_svi_normal_equations_match_every_grid_point(monkeypatch, n):
    rng = np.random.default_rng(174 + n)
    strikes = np.linspace(23500., 24100., n)
    strikes[n // 2] = strikes[n // 2 - 1]       # both ATM legs
    k = np.log(strikes / 23801.)
    w = rng.uniform(0.10, 0.24, n) ** 2 * 5. / 365.
    m, s = np.meshgrid(np.linspace(-0.01, 0.01, 15), np.geomspace(1e-4, 1.0, 15))
    m, s = m.ravel(), s.ravel()
    y = (k[None, :] - m[:, None]) / s[:, None]
    x = np.stack([np.ones_like(y), y, np.sqrt(y * y + 1.)], axis=2)
    gram = np.einsum("gni,gnj->gij", x, x) + 1e-12 * np.eye(3)[None]
    rhs = np.einsum("gni,n->gi", x, w)
    original = np.linalg.solve
    seen = []

    def check(a, b):
        assert a.tobytes() == gram.tobytes()
        assert b.tobytes() == rhs[..., None].tobytes()
        seen.append(len(a))
        return original(a, b)

    monkeypatch.setattr(np.linalg, "solve", check)
    svi._solve(k, w, m, s)
    assert seen == [225]
