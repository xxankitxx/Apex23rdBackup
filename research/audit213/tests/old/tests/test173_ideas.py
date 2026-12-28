"""Ideas board parity on synthetic quotes and overlapping 1-Hz windows."""
from datetime import datetime

import numpy as np

from apex.engine import ideas
from apex.engine.ideas import i00_move_clock as clock, i06_aggressors as agg


def test_rolling_clock_preserves_first_plateaus_and_original_indices():
    rng = np.random.default_rng(173)
    threshold = 100 * (1 + clock.SWING)
    tape = np.repeat([100., threshold, 100., 96., 102., 99.], 120)
    for prices in (tape, np.full(700, 100.), np.arange(1., 701.),
                   np.cumsum(rng.choice([0., -5., 5.], 700)) + 26000.,
                   np.round(rng.normal(25000., 20., 700)), tape - 100.):
        for i in range(0, 370, 7):
            window = prices[i:i + 310]
            assert clock._spot_leg(window) == clock.zigzag(window.tolist())
    assert clock._spot_leg(tape) == (-1, 480, 600)


def test_history_and_chain_keep_distinct_missing_values():
    b = ideas.Board("2026-10-29", tape=False)
    b.hist = ideas.History(3)
    row = dict(strike=26000, rr="CE", expiry="2026-11-03", bid=5, ask=6, ltp=5.1,
               tbq="2", tsq=3, oi=float("inf"), iv="bad", gamma=.1, theta=-.1, vega=None)
    for i in range(7):
        b.feed_rows(i, datetime(2026, 10, 29, 10), 26000, None, row["expiry"], [dict(row, ttq=i)])
    key = (26000, "CE")
    assert b.env.chain[key]["oi"] is None and b.env.chain[key]["iv"] is None
    expected = [[i, 5.1, 5., 6., 5.5, 2., 3., i, np.nan, np.nan, np.nan, .1, -.1, np.nan] for i in (4, 5, 6)]
    np.testing.assert_equal(b.hist.table(key), expected)
    assert not b.hist.table(key).flags.writeable


def test_aggressors_pack_only_required_columns_and_preserve_padding(monkeypatch):
    b = ideas.Board("2026-10-29", tape=False)
    for i in range(8):
        rows = [dict(strike=k, rr=rr, expiry="2026-11-03", bid=i, ask=i+1, ltp=i, ttq=100*i)
                for k in (26000, 26050) for rr in ("CE", "PE") if k == 26000 or i >= 2]
        b.feed_rows(i, datetime(2026, 10, 29, 10), 26000, None, "2026-11-03", rows)
    expected = np.full((4, 8, len(ideas.OPT_FIELDS)), np.nan)
    for i, key in enumerate(b.env.chain):
        t = b.hist.table(key)
        expected[i, -len(t):] = t
    classify = agg._classify
    def check(x, now, ttq_col):
        np.testing.assert_equal(x, expected[:, :, [0, 1, 2, 3, 7]])
        actual = classify(x, now, ttq_col)
        np.testing.assert_equal(actual, classify(expected, now))
        return actual
    monkeypatch.setattr(agg, "_classify", check)
    assert agg.Idea().update(b.env)["state"] != "WARMING"
