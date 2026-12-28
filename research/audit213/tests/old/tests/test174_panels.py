"""Generated, offline checks of the AVWAP display feeds."""
import builtins
from types import SimpleNamespace

import numpy as np
import pytest

from apex import engine_main
from apex.engine import revisit


@pytest.mark.parametrize("missing", [
    "revisit", "revprob", "moneymap", "sidewatch", "sidewatch_samples", "track", "agree"
])
def test_display_preload_retries_without_reading_data(monkeypatch, missing):
    original = builtins.__import__
    reads = []

    def unavailable(name, globals=None, locals=None, fromlist=(), level=0):
        if level and name == "engine" and missing in (fromlist or ()):
            raise ImportError(missing)
        return original(name, globals, locals, fromlist, level)

    with monkeypatch.context() as patch:
        patch.setattr(builtins, "__import__", unavailable)
        assert engine_main._preload_avwap_panels() is False
    monkeypatch.setattr(builtins, "open", lambda *args, **kwargs: reads.append(args))
    assert engine_main._preload_avwap_panels() is True
    assert reads == []


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
@pytest.mark.parametrize("i", [0, 6, 59, 68])
def test_contract_means_match_individual_compacted_samples(dtype, i):
    rng = np.random.default_rng(174)
    n = 2 * (revisit.MAXK + 2)
    side = ("CE", "PE")
    columns = {(23000 + (j // 2) * 50, side[j % 2]): c for j, c in enumerate(rng.permutation(n))}
    bid = rng.uniform(0.01, 3000, (70, n)).astype(dtype)
    ask = bid + rng.uniform(0, 1, bid.shape).astype(dtype)
    bid[::3, ::5] = np.nan
    bid[:, ::11] = -0.
    ask[::2, ::7] = np.inf
    ask[:, ::13] = bid[:, ::13] - 1.
    ask[:, ::17] = bid[:, ::17]
    bid[60:] = 1.  # no sample may come from the next minute
    ask[60:] = 2.
    oi = rng.integers(-2, 6, bid.shape)
    x = np.arange(70, dtype=float)
    day = SimpleNamespace(i=i, t_open=1., spot=x, fwd=x, col=columns, bid=bid, ask=ask, oi=oi)
    live = revisit.Live("2026-12-22", "2026-12-29")
    assert live._read(0, day)
    assert len(live.slot) == revisit.MAXK
    end = min(i+1, 60)
    rows = slice(max(0, end - revisit.SAMPLE_S), end)
    for (strike, rr), c in columns.items():
        j = (strike - 23000) // 50
        if j >= revisit.MAXK:
            assert strike not in live.slot
            continue
        assert live.slot[strike] == j
        b, a = bid[rows, c].astype(float), ask[rows, c].astype(float)
        valid = np.isfinite(b) & np.isfinite(a) & (b > 0) & (a >= b)
        px, spr, volume = (live.ce, live.cs, live.oc) if rr == "CE" else (live.pe, live.ps, live.op)
        if valid.any():
            assert px[0, j] == (0.5 * (b + a))[valid].mean()
            assert spr[0, j] == (a - b)[valid].mean()
        else:
            assert np.isnan(px[0, j]) and np.isnan(spr[0, j])
        if oi[end-1, c] > 0:
            assert volume[0, j] == oi[end-1, c]
        else:
            assert np.isnan(volume[0, j])


def test_latest_priced_reference_keeps_full_breakdown_and_older_votes(monkeypatch):
    m = 19
    spot = np.full(m + 1, 24999.)
    spot[m - 3] += 20
    forward = spot + 8.
    times = (90000. - 60 * np.arange(m + 1)) / revisit.YEAR_S
    strikes = np.array([25000.])
    ce = (100. + np.arange(m + 1) % 5)[:, None]
    pe = np.full_like(ce, 90.)
    ce[m - revisit.GAP_MIN, 0] = np.nan
    ce[m - revisit.GAP_MIN - 1, 0] = 0.4
    refs = [revisit.compare(m, j, spot, forward, times, strikes[0], ce[:, 0], True)
            for j, _ in revisit.visits(spot, m)[:revisit.MAX_REFS]]
    valid = [item for item in refs if item]
    assert len(valid) > 1 and valid[0]["m0"] == m - revisit.GAP_MIN - 2

    price = revisit._price
    calls = []

    def measured(*args):
        calls.append(args)
        return price(*args)

    monkeypatch.setattr(revisit, "_price", measured)
    finding, = revisit.scan(m, spot, forward, times, strikes, ce, pe)
    assert all(finding[key] == value for key, value in valid[0].items())
    assert finding["refs"] == len(valid)
    assert finding["beats"] == sum(item["extra"] > 0 for item in valid)
    assert len(calls) == 6 + len(valid) - 1  # three for each side, one for each older vote
