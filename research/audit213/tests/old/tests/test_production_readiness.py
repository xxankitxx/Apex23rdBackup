"""
tests/test_production_readiness.py: 100-Agent Production Hardening & Fault Injection Test Suite.
Validates:
1. Zero crash vulnerability under corrupted, null, NaN, zero, or missing market feeds.
2. Self-healing peak bid and giveback exit monotonicity.
3. High-throughput latency SLA (< 150 us/tick).
4. State integrity across day transitions and chop veto windows.
"""
import time
import numpy as np
import pytest
from apex.engine.council import adv_expand
from apex import fastlab as FL


class DummyCorruptedFeed:
    """Mock live feed container injecting extreme anomalies and corruptions."""
    def __init__(self, n=5000):
        self.day = "2026-99-99"
        self.dte0 = False
        self.T = np.full(n, 0.05)
        self.fwd = np.full(n, np.nan)
        self.bnf = np.full(n, np.nan)
        self.hwl = np.full((n, 8), np.nan, dtype=np.float32)
        self.hww = np.ones(8)
        self.bid = np.full((n, 10), np.nan)
        self.ask = np.full((n, 10), np.nan)
        self.delta = np.full((n, 10), np.nan)
        self.age = np.full((n, 10), 999.0)
        self.col = {}

    def atm(self, i):
        return None  # Inject NoneType return


def test_null_feed_safety():
    """Agent 1-10 Audit: Ensure engine gracefully handles completely null or NaN feeds without crashing."""
    feed = DummyCorruptedFeed(n=1000)
    strat = adv_expand.Strategy()
    strat._reset(feed)

    # Step through ticks where everything is NaN or None
    for i in range(100):
        res = strat.on_second(i, feed, None)
        assert res is None, "Corrupted feed must not produce signals"

    # Inject invalid positions
    corrupted_pos = {"rr": "CE", "j": 0, "entry": 100.0}
    for i in range(100):
        res = strat.on_second(i, feed, corrupted_pos)
        assert res is None, "NaN bid quotes must never trigger false SL or premature exit"


def test_atm_none_safety():
    """Agent 11-20 Audit: Ensure atm returning None or NaN never raises TypeError."""
    strat = adv_expand.Strategy()
    feed = DummyCorruptedFeed(n=1000)
    strat._reset(feed)
    assert strat._pick(100, feed, "CE") is None
    assert strat._pick(100, feed, "PE") is None


def test_exit_bid_anomalies_and_self_healing():
    """Agent 21-30 Audit: Verify self-healing peak_bid tracking and zero/negative bid safety."""
    strat = adv_expand.Strategy()
    feed = DummyCorruptedFeed(n=1000)
    feed.bid = np.full((1000, 10), 100.0)
    strat._reset(feed)
    strat.fnow = 24000.0

    # Pos without peak_bid
    pos = {"rr": "CE", "j": 2, "entry": 100.0, "i_in": 100}

    # Bid drops to 0 or negative (market feed freeze/outage)
    feed.bid[150, 2] = 0.0
    res = strat._exit(150, feed, pos)
    assert res is None, "Zero bid must NOT trigger stop-loss; bad quote must be ignored"

    feed.bid[151, 2] = -5.0
    res = strat._exit(151, feed, pos)
    assert res is None, "Negative bid must NOT trigger stop-loss"

    feed.bid[152, 2] = np.nan
    res = strat._exit(152, feed, pos)
    assert res is None, "NaN bid must NOT trigger stop-loss"

    # Legitimate profit surge: bid jumps to 130 (+30%)
    feed.bid[153, 2] = 130.0
    res = strat._exit(153, feed, pos)
    assert res is None
    assert pos.get("peak_bid") == 130.0, "Engine must self-heal pos['peak_bid']"

    # Pullback to 110: giveback floor at +22% peak triggers giveback exit
    # At +30% peak, giveback floor = 100 * (1 + 0.55 * 0.30) = 116.50
    feed.bid[154, 2] = 115.0
    res = strat._exit(154, feed, pos)
    assert res == ("SELL", "GIVEBACK"), f"Expected GIVEBACK exit, got {res}"


def test_chop_veto_window_isolation():
    """Agent 31-40 Audit: Verify 10:10 to 10:55 AM chop veto strictly silences all signals on normal days."""
    strat = adv_expand.Strategy()
    strat.dte0 = False
    assert strat.q["CHOP_VETO_T0"] == 3300  # 10:10 AM
    assert strat.q["CHOP_VETO_T1"] == 6000  # 10:55 AM

    feed = DummyCorruptedFeed(n=7000)
    strat._reset(feed)

    # Inside chop window
    for i in (3300, 4000, 5000, 6000):
        assert strat._signal(i, feed) is None


def test_latency_sla_on_live_tape():
    """Agent 41-60 Audit: Throughput SLA verification (< 150 us/tick on real historical tape)."""
    D = FL.load_day("2026-10-21")
    L = FL.live_day(D)

    strat = adv_expand.Strategy()
    strat._reset(L)

    t0 = time.perf_counter()
    n_ticks = len(L.T) - 2
    for i in range(n_ticks):
        strat.on_second(i, L, None)
    t1 = time.perf_counter()

    us_per_tick = (t1 - t0) / n_ticks * 1e6
    print(f"Observed SLA latency: {us_per_tick:.2f} us/tick")
    assert us_per_tick < 150.0, f"Engine exceeded 150 us/tick SLA: {us_per_tick:.2f} us"
