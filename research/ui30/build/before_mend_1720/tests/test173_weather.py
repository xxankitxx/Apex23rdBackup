"""Snapshot-local weather reuse must preserve the individual lookbacks."""
from datetime import datetime

import numpy as np
import pytest

from apex import config
from apex.engine import weather


OPEN = datetime(2026, 11, 6, 9, 15, tzinfo=config.IST).timestamp()


def test_mark_windows_have_independent_gap_boundaries():
    for gap in (None, 10, 20, 40):
        # Feed histories in ascending order. Include a later print outside the photo.
        wx = weather.Weather(norms=False)
        for i in range(60, -2, -1):
            if i != gap:
                wx.feed_spot(OPEN + (60 - i) * 60, 24000 + (i % 2))
        t = OPEN + 3600
        b = wx.base(t)
        assert wx.base(t + 0.5) is b
        assert b["speed15"] == (None if gap == 10 else 1.0)
        assert b["er30"] == (None if gap in (10, 20) else 0.0)
        assert b["er60"] == (0.0 if gap is None else None)
        assert b["reversals60"] == (59 if gap is None else None)
        assert wx.base(t + 6)["speed15"] is None


def test_sector_masks_do_not_narrow_later_groups():
    wx = weather.Weather(norms=False)
    groups = ["it", "bank", "energy", "other", "bank", "other"]
    weights = [2, 4, 6, 8, 9, 0]
    wx.feed_hw(OPEN, [100] * 6, weights, groups)
    wx.feed_hw(OPEN + 60, [101, 98, 103, 96, np.nan, 120], weights, groups)
    wx.feed_spot(OPEN + 60, 10000)
    b = wx.base(OPEN + 60)
    assert b["wmove60"] == -20
    assert [b["wmove60_" + k] for k in ("bank", "it", "energy", "other")] == [-8, 2, 18, -32]
    assert wx.base(OPEN + 66)["wmove60_bank"] is None


def test_wmove_integer_mask_cannot_silently_select_rows_by_index():
    args = ([1., 61.], [np.array([100., 100., 100.]), np.array([101., 102., 112.])],
            [10., 20., 30.], 61., 60, 100.)
    assert weather.wmove(*args, mask=[True, False, True]) == pytest.approx(3.7)
    with pytest.raises(TypeError):
        weather.wmove(*args, mask=[1, 0, 1])


def test_norms_use_unrounded_volatility(monkeypatch):
    norms = {"n_days": 4, **{k: [0.123] * 10 for k in ("range", "rv5", "fut_vol", "hw_vol")}}
    wx = weather.Weather(norms=norms)
    for i in range(301):
        wx.feed_spot(OPEN + i, 24000 + i % 7)
    rv = weather.rv
    raw = rv(wx.spot_t, wx.spot_p, OPEN + 300, 300)
    spans = []

    def record(ts, ps, t, span):
        spans.append(span)
        return rv(ts, ps, t, span)

    monkeypatch.setattr(weather, "rv", record)
    b = wx.base(OPEN + 300)
    assert b["rv5"] == round(raw, 2)
    assert b["rv5_vs_norm"] == round(raw / 0.123, 3) != round(b["rv5"] / 0.123, 3)
    assert sorted(spans) == [60, 300, 900]
