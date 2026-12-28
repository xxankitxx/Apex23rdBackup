"""Generated inputs exercising the boundaries between market and forecast updates."""
from collections import deque

import numpy as np

from apex import config, table
from apex.engine import flow, market
from apex.forecast_lab import core


def test_flow_totals_on_clock_gaps_rollback_and_ring_wrap(monkeypatch):
    monkeypatch.setattr(config, "MAX_ROWS", 5)
    monkeypatch.setattr(market, "WIN", 6)
    m = market.Market()
    f = flow.Flow(m.n)
    times = (0., .1, 3., 11., 31., 61., 61.01, 2., 2.1, 2.2, 33., 61., 70.)
    prior = None
    for i, offset in enumerate(times):
        s = np.zeros(m.n, dtype=table.ROW_DTYPE)
        s["tbq"] = [20. + i, -0., np.nan, 1., 1e99]
        s["tsq"] = [10., 12., 8., -1., 2e99]
        s["ttq"] = i
        s["ltp"], s["ask"], s["bid"] = 31., 31., 29.
        s["depth_ns"] = 1 if i % 2 else 0
        for key in ("bq", "aq", "bo", "ao"):
            s[key][:] = [np.nan, 1., 0., -0., 2.]
            s[key][0, 0] = 3.
        s.flags.writeable = False
        now = 1_810_000_000. + offset
        m.push(s, now)
        assert m.sb[0, m.k] == (6. if i % 2 else 0.)
        assert np.isnan(m.sbo[1, m.k])
        if prior is not None and now > prior:
            f.update(m, now - prior)
            a, b = (np.where(s[name] > 0, s[name], np.nan) for name in ("tbq", "tsq"))
            expected = np.where((a + b) > 0, (a - b) / (a + b), np.nan)
            assert expected.tobytes() == f.imb_t.tobytes()
            assert (expected - m.imb_t_ago(30)).tobytes() == f.imb_t_chg.tobytes()
            assert all(now - 10. < t <= now for t, *_ in f._volume)
        prior = now


def test_measured_decay_after_pair_gap_and_clock_change_matches_fresh_lab():
    lab = core.Lab()
    strike = 25000.
    lab.chain = dict(t=600., T=.002)
    lab.last_t = 600.
    stamps = np.arange(300., 601., 5.)
    f = strike + np.sin(stamps / 7.)
    for rr in (0, 1):
        px = core.b76(f, strike, .002 + (600. - stamps) / core.SPY, .15, rr == 0)
        lab.opt_hist[strike, rr] = deque(zip(stamps.tolist(), px.tolist(), f.tolist()), maxlen=len(stamps))

    def check():
        for rr in (1, 0):
            fresh = core.Lab()
            fresh.chain = lab.chain.copy()
            fresh.last_t = lab.last_t
            fresh.opt_hist = {k: q.copy() for k, q in lab.opt_hist.items()}
            ref = fresh._measured_decay(strike, rr, window=300., min_blocks=3)
            assert ref is not None and ref["blocks"] >= 3
            assert lab._measured_decay(strike, rr, window=300., min_blocks=3) == ref

    check()
    lab.last_t += 5.
    lab.opt_hist[strike, 0].append((605., 65., 25001.))
    check()
    lab.opt_hist[strike, 1].append((605., 64., 25001.))
    check()
    lab.chain["T"] *= .9
    check()
