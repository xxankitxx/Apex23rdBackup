"""Synthetic AVWAP boundary cases. No market data or running engine required."""
import numpy as np
import pytest

from apex.engine import avwap as av


def _session(day, n):
    c = np.full(n, 100.)
    return (day, c + 1., c - 1., c, np.ones(n))


def test_indices_keep_empty_sessions_gaps_ties_and_first_bar_of_today():
    prior = [_session("2026-12-01", 2), _session("2026-12-02", 0),
             _session("2026-12-03", 6), _session("2026-12-04", 1)]
    today = _session("2026-12-07", 5)
    prior[0][1][1] = np.inf
    prior[2][1][:3] = np.nan
    prior[2][1][3] = prior[3][1][0] = 104.
    today[2][:2] = 96.
    today[1][2] = 110.
    today[4][0] = np.inf
    today[4][1] = -3.
    saved = [[x.copy() for x in s[1:]] for s in prior + [today]]
    lv = av.levels(prior, today, 2)
    assert lv == dict(px=100., hi=100.5, lo=None, hi_at=("2026-12-03", 3),
                      lo_at=("2026-12-07", 0), hi_px=104., lo_px=96.,
                      n_prior=4, last_prior="2026-12-04")
    assert av.levels(prior, today, 3)["hi_at"] == ("2026-12-07", 2)
    for s, orig in zip(prior + [today], saved):
        np.testing.assert_array_equal(s[1:], orig)


@pytest.mark.parametrize("read_first", [True, False])
def test_rollover_close_once_gap_and_final_bar(tmp_path, read_first):
    path = tmp_path / "minutes.jsonl"
    live = av.Live("2026-12-07", 0., prior=[], path=path)
    live.update(0, 100., 20.)
    live.update(59, 100., 23.)
    live.update(60, 140., 26.)
    assert live.read(119.99) is None
    if read_first:
        live.read(120)
    live.update(120, 5., 29.)
    lv = live.read(120)
    assert lv["px"] == 140. and lv["lo"] == 120. and lv["hi"] == 140.
    assert lv is live.read(179)
    assert av.band(av.gap(lv, "CE")) == "near"
    assert av.card(live, 179)["hi_at"] == "7 Dec 09:16"
    assert live.read(240) is None
    end = av.NBAR * 60
    live.update(end - 1, 180., 32.)
    assert live.read(end)["hi_at"] == (live.day, av.NBAR - 1)
    assert live.read(end) is live.read(end + 120)
    assert len(path.read_text().splitlines()) == 4
