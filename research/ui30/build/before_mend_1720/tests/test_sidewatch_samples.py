"""Synthetic, bounded second observations for the detached dashboard worker."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

from apex.engine import sidewatch, sidewatch_samples as samples


def pair(monkeypatch):
    day, expiry = "2026-12-21", "2026-12-22"
    n = 2_100
    columns = {(24900, "CE"): 0, (25100, "PE"): 1}
    for rr in ("CE", "PE"):
        for step in (-1, 0, 1, 2):
            k = (25000 + step * (50 if rr == "PE" else -50), rr)
            if k not in columns:
                columns[k] = len(columns)
    D = SimpleNamespace(day=day, expiry=expiry, col=columns, i=n-1,
                        fwd=np.full(n, 25000.), spot=np.full(n, 25000.), fwd_fresh=np.ones(n, dtype=bool),
                        fut=np.full(n, 25010.), fvw=np.full(n, 25005.))
    shape = (n, len(columns))
    D.ltp = np.full(shape, 105., np.float32)
    D.ltp[:, 1] = 95.
    D.ltp[920, 0] = 98.
    D.ltp[1_100:1_200, 0] = 108.
    D.ltp[1_200:, 0] = 109.
    D.avg = np.full(shape, 100., np.float32)
    D.ttq = np.arange(1, n+1, dtype=np.float32)[:, None] * np.ones(shape, dtype=np.float32)
    D.age = np.full(shape, .5, np.float32)
    prev = {k: (100., 1000., -1) for k in columns}
    monkeypatch.setattr(sidewatch, "load_prev", lambda *args: (prev, "2026-12-18", None))
    return sidewatch.Live(day, expiry), D


def test_complete_and_ordered_sampled_bars_only(monkeypatch):
    watch, d = pair(monkeypatch)
    first = watch.minute(d, 898)["samples"]
    assert first["CE"]["latest"] is None
    initial = watch.minute(d, 899)["samples"]
    assert initial["t"] == "09:30" and initial["PE"]["latest"]["below"]
    assert initial["PE"]["prior"] is None
    assert watch.minute(d, 1258)["samples"]["CE"]["five"]["t"] == "09:30"
    s = watch.minute(d, 1259)["samples"]
    json.dumps(s, allow_nan=False)
    assert len(s["near"]) == 8
    assert s["future"] == {"mid": 25010., "today": 25005.}
    assert s["PE"]["prior"]["t"] == "09:30" and s["PE"]["prior"]["stayed_below"]
    assert s["CE"]["five"]["t"] == "09:35" and s["CE"]["five"]["bounce"]
    assert s["CE"]["one"]["t"] == "09:36" and s["CE"]["one"]["stayed_above"]
    assert s["CE"]["one"]["close"] > s["CE"]["five"]["close"]
    # Only the latest 15m context can change when new 15m closes at 09:45.
    s = watch.minute(d, 1799)["samples"]
    assert s["PE"]["latest"]["t"] == "09:45" and s["PE"]["prior"]["t"] == "09:30"
    d.ltp[1800:, :] = 1e6
    assert watch.minute(d, 1799)["samples"] == s


@pytest.mark.parametrize("field,bad", [("age", 6.), ("age", -1.), ("avg", 0.),
                                       ("ltp", np.nan), ("ttq", 0.), ("ttq", np.inf)])
def test_holes_are_not_confirmation(monkeypatch, field, bad):
    watch, d = pair(monkeypatch)
    getattr(d, field)[15, 1] = bad
    assert watch.minute(d, 1259)["samples"]["PE"]["prior"] is None
    getattr(d, field)[1259, 1] = bad
    assert watch.minute(d, 1259)["samples"]["PE"] is None


def test_no_carry_across_gaps_or_wrong_expiry(monkeypatch):
    watch, d = pair(monkeypatch)
    d.fwd_fresh[1200] = False
    assert watch.minute(d, 1259)["samples"]["CE"]["one"] is None
    d.fwd_fresh[1259] = False
    assert watch.minute(d, 1259)["samples"] is None
    d.expiry = "2026-12-29"
    assert watch.minute(d, 1319)["samples"] is None


def test_fresh_quote_without_recent_trades_does_not_validate_the_pair(monkeypatch):
    watch, d = pair(monkeypatch)
    d.ttq[1200:1260, 0] = 1200.
    view = watch.minute(d, 1259)
    assert view["samples"]["CE"] is None and view["samples"]["PE"] is not None
    assert not any(r["strike"] == 24900 for r in view["samples"]["near"])


def test_touch_cross_and_no_trades(monkeypatch):
    watch, d = pair(monkeypatch)
    d.ltp[40, 1] = 100.
    assert not watch.minute(d, 1259)["samples"]["PE"]["prior"]["below"]
    d.avg[400:900, 1] = 110.
    d.ltp[40, 1] = 101.
    r = watch.minute(d, 1259)["samples"]["PE"]["prior"]
    assert r["below"] and not r["stayed_below"]
    d.ttq[:900, 1] = 900.
    assert watch.minute(d, 1259)["samples"]["PE"]["prior"] is None


def test_no_unconfirmed_pivot_and_correct_turnover(monkeypatch):
    watch, d = pair(monkeypatch)
    d.ltp[130, 0] = 115.
    d.avg[119, 0] = 96.
    assert watch.minute(d, 298)["samples"]["CE"]["pivots"] == []
    assert watch.minute(d, 299)["samples"]["CE"]["pivots"] == [
        {"kind": "high", "t": "09:17", "known": "09:20", "line": 102.67,
         "rank": 500.0, "broke": False, "prominence": 10.0, "departure": 10.0}]


def test_optional_enrichment_cannot_change_original_panel(monkeypatch):
    watch, d = pair(monkeypatch)
    prev = watch.minute(d, 1259)
    expected = {**prev, "samples": None}
    monkeypatch.setattr(samples, "evidence", lambda *args: 1 / 0)
    assert watch.minute(d, 1259) == expected
