"""Exact equivalence with independently evaluated barriers and SVI grids."""
import math

import numpy as np
import pytest

from apex.quant import passage, svi


def _separate_exit(c, width, mu, s, sign, horizons):
    end = float(max(horizons))
    split = width * width / (s * s)
    lt = np.linspace(math.log(min(end, split) * 1e-4), math.log(end), 240)
    t = np.exp(lt)
    f = np.empty_like(t)
    short = t < split
    tt = t[short, None]
    x = c + 2.0 * np.arange(-4, 5)[None, :] * width
    f[short] = ((x / (s * math.sqrt(2.0 * math.pi) * tt ** 1.5))
                * np.exp(-(x * x) / (2.0 * s * s * tt))).sum(axis=1)
    if (~short).any():
        n = np.arange(1, 9)
        lam = (n * math.pi / width) ** 2 * s * s / 2.0
        coef = ((math.pi * s * s / (width * width)) * n * np.where(n % 2 == 1, 1.0, -1.0)
                * np.sin(n * math.pi * (width - c) / width))
        f[~short] = (coef[None, :] * np.exp(-lam[None, :] * t[~short, None])).sum(axis=1)
    drift = sign * mu * c / (s * s) - mu * mu * t / (2.0 * s * s)
    y = f * np.exp(np.clip(drift, -700.0, 700.0)) * t
    total = np.concatenate([[0.0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(lt))])
    return np.clip(np.interp(np.log(horizons), lt, total), 0.0, 1.0)


@pytest.mark.parametrize("a,b,mu,s,horizons", [
    (33.0, 17.0, 0.075, 1.2, passage.HORIZONS),
    (16.0, 14.0, -0.05, 1.0, passage.HORIZONS),
    (3.0, 8.0, -0.013, 1.75, passage.HORIZONS),
    (2.0, 3.5, 0.0, 1.0, (1000., 1., 50., 1.)),
    (40.0, 32.0, 0.03, 1.0, (5., 15., 30.)),
])
def test_each_barrier_matches_independent_integration(a, b, mu, s, horizons):
    up, down, ever = passage.two_barrier(a, b, mu, s, horizons)
    for got, c, sign in ((up, a, 1.), (down, b, -1.)):
        expected = _separate_exit(c, a + b, mu, s, sign, horizons)
        assert got.tobytes() == expected.tobytes()
    assert ever == passage.up_first_ever(a, b, mu, s)


def test_smile_search_preserves_every_candidate_and_tie_order(monkeypatch):
    strikes = np.arange(23500, 24150, 50)
    fwd = 23810.
    span = float(np.ptp(np.log(strikes / fwd)))
    zooms = iter((1., 0.25, 0.06))
    solve = svi._solve
    mc, sc, best = 0., span / 2, float("inf")

    def check(k, w, m, s):
        nonlocal mc, sc, best
        zoom = next(zooms)
        mg = mc + zoom * span * np.linspace(-1., 1., 15)
        sg = np.clip(sc * np.exp(zoom * 2. * np.linspace(-1.5, 1.5, 15)), 1e-4, 1.)
        for got, expected in zip((m, s), np.meshgrid(mg, sg)):
            assert got.tobytes() == expected.ravel().tobytes()
        result = solve(k, w, m, s)
        errors = result[-1]
        i = int(np.argmin(errors))
        if np.isfinite(errors[i]) and errors[i] <= best:
            mc, sc, best = float(m[i]), float(s[i]), float(errors[i])
        return result

    monkeypatch.setattr(svi, "_solve", check)
    iv = 0.13 + 4e-7 * (strikes - fwd) ** 2
    assert svi.fit(strikes, iv, fwd, 5. / 365.) is not None
    assert next(zooms, None) is None
