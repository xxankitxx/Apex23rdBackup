"""Generated chains only. Check pressure and gamma against the full NumPy paths."""
from datetime import datetime, timedelta
import json
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config, greeks
from apex.engine import gex
from apex.engine.levels import Pressure
from apex.engine_main import Engine


NOW = datetime(2026, 12, 22, 15, 25, tzinfo=config.IST)
W0, W1 = "2026-12-22", "2026-12-29"


def _full_gamma(F, ks, T, iv):
    return greeks.greeks(F, ks, T, iv, np.ones_like(ks, dtype=bool))["gamma"]


@pytest.mark.parametrize("n", [6, 7, 21, 40, 41, 75, 129])
def test_gamma_and_all_flip_rows_bit_exact(n):
    rng = np.random.default_rng(175 + n)
    F = 25025.01
    ks = np.linspace(24025, 26025, n)
    grid = F * (1.0 + np.linspace(-gex.GRID_PCT, gex.GRID_PCT, gex.GRID_N))
    ce, pe = rng.uniform(0, 1e6, (2, n))
    iv = rng.uniform(0.011, 0.6, n)
    for T in (600 / (365 * 86400), 7 / 365, 1e-10):
        for x, vols in ((F, iv), (grid[:, None], np.broadcast_to(iv, (len(grid), n)))):
            ref = _full_gamma(x, ks, T, vols)
            assert gex._gamma(x, ks, T, vols).tobytes() == ref.tobytes()
        expected = np.sum(np.nan_to_num(ref) * (ce - pe), axis=1) * grid * grid * 0.01
        assert gex.GexMap._net_at(grid, ks, ce, pe, T, iv, F).tobytes() == expected.tobytes()
    iv[1:4] = (np.inf, -np.inf, np.nan)
    assert gex._gamma(F, ks, T, iv).tobytes() == _full_gamma(F, ks, T, iv).tobytes()


def test_strict_underflow_uses_full_greeks(monkeypatch):
    calls = []
    original = greeks.greeks

    def checked(*args):
        calls.append(True)
        return original(*args)

    monkeypatch.setattr(greeks, "greeks", checked)
    with np.errstate(under="raise"), pytest.raises(FloatingPointError):
        gex._gamma(25000., np.array([25100.]), 1e-8, np.array([0.1]))
    assert calls == [True]


@pytest.mark.parametrize("d", [-1, 1])
def test_regime_uses_unrounded_balance(d):
    for offset, expected in [(-1e-10, "MIXED"), (1e-10, "DAMPEN" if d > 0 else "AMPLIFY")]:
        a, b = (11 + offset, 9) if d > 0 else (9, 11 + offset)
        oi = {str(k): dict(call=a, put=b) for k in range(24000, 26001, 50)}
        v = gex.GexMap().compute(oi, W1, NOW, 25000., {}, 0.13)
        assert v["balance"] == d * 0.1 and v["regime"] == expected


def _walls(ks, oi, near, side):
    if not near.any():
        return []
    q75 = np.percentile(oi[near], 75)
    result = []
    for j, k in enumerate(ks):
        if not near[j] or not side(k):
            continue
        nb = [oi[x] for x in range(max(0, j - 3), min(len(ks), j + 4)) if x != j]
        if oi[j] > 0 and oi[j] >= q75 and nb and oi[j] >= 2.0 * np.mean(nb):
            result.append((float(k), float(oi[j])))
    return result


@pytest.mark.parametrize("n", [0, 1, 5, 13, 18, 20, 21])
def test_walls_quartile_ties_neighbors_and_partial_oi(n):
    rng = np.random.default_rng(175 + n)
    ks = np.arange(22000, 28001, 50, dtype=float)
    near = (ks >= 24500) & (ks < 24500 + 50 * n)
    oi = np.full(len(ks), 50.)
    for x in (np.nextafter(100., 0.), 100., np.nextafter(100., np.inf), -1., np.nan, np.inf):
        oi[60] = x
        with np.errstate(invalid="ignore"):
            assert Pressure._walls(ks, oi, near, bool) == _walls(ks, oi, near, bool)
    for oi in (rng.integers(1, 20, len(ks)), rng.random(len(ks)), np.full(len(ks), 2**53 + 1)):
        before = oi.copy()
        for side in (lambda k: k > 24950, lambda k: k < 24950):
            assert Pressure._walls(ks, oi, near, side) == _walls(ks, oi, near, side)
        assert oi.tobytes() == before.tobytes()


def test_gex_partial_rows_duplicate_keys_and_error_order():
    m = gex.GexMap()
    oi = {str(k): {"call": None, "put": 3} for k in range(24800, 25050, 50)}
    assert m.compute(oi, W0, NOW, 25000., {}, .15)["why"].startswith("too few")
    oi["25000.0"] = {"put": 0}  # Both keys resolve to the canonical 25000.
    v = m.compute(oi, W0, NOW, 25000., {}, .15)
    assert v["ok"] and [k for k, _ in v["strikes"]].count(25000.) == 2
    oi["24800"]["put"] = "bad put"
    oi["30000"] = {"call": "bad call"}
    assert "bad call" in m.update(1, oi, W0, NOW, 25000., {}, .15)["why"]
    del oi["30000"]
    assert "bad put" in m.update(2, oi, W0, NOW, 25000., {}, .15)["why"]


def test_150_options_two_expiries_and_chain_age(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    chain = tmp_path / "chain_latest.json"
    p = Pressure()
    table = SimpleNamespace()
    fields = {"chain_version": 1, "chain_ns": int(NOW.timestamp() * 1e9)}
    table.c = fields.get
    opts = [dict(id=i, expiry=W0 if i < 76 else W1, strike=24100 + 50 * ((i % 76) // 2))
            for i in range(150)]
    engine = SimpleNamespace(pressure=p, opts=opts, atm_iv=.13,
                             greek={i: {"iv": 12. + i / 100.} for i in range(150)})
    engine.greek[40]["iv"] = np.nan
    engine.greek[41] = {}
    ref, actual = gex.GexMap(), gex.GexMap()
    limit = int(gex.STALE_X * config.CHAIN_POLL_S)
    for t, expiry, F in [(0, W0, 25005.), (limit, W0, 25005.), (limit + 1, W0, 25005.01),
                         (limit + 2, W1, 25005.01)]:
        engine.now_dt = NOW + timedelta(seconds=t)
        now_ns = int(engine.now_dt.timestamp() * 1e9)
        table.now_ns = lambda: now_ns
        if expiry != p.expiry:
            scale = 1 if expiry == W0 else 3
            oi = {str(k): dict(call=scale * (1500 if k == 25100 else 100),
                               put=scale * (1500 if k == 24900 else 100))
                  for k in range(23150, 26900, 50)}
            chain.write_text(json.dumps(dict(expiry=expiry, oi=oi)), encoding="utf-8")
            fields.update(chain_version=scale, chain_ns=now_ns)
        p.refresh(table, F)
        engine.fwd, engine.w0 = F, expiry
        assert p.expiry == expiry and p.oi0 == oi
        engine.gex = actual
        Engine.update_gex(engine, F)
        with monkeypatch.context() as patch:
            patch.setattr(gex, "_gamma", _full_gamma)
            engine.gex = ref
            Engine.update_gex(engine, F)
        assert actual.v["ok"] and actual.v["flip"] is not None
        assert vars(actual) == vars(ref)
        assert actual.stale() == p.stale() == (t == limit + 1)
        for d in (-1, 1):
            assert actual.advise(d, F) == ref.advise(d, F)
            assert (p.destination(F, d) is None) == p.stale()

