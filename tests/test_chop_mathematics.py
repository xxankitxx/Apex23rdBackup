"""Test Suite for Mathematical Choppy-Range Pre-Trade Risk Gates.
Tests the quantitative account-level entry defenses in apex/engine/conductor.py:
1. Daily Max Drawdown Circuit Breaker (-20% of starting bankroll).
2. Directional Whipsaw Pause (2 consecutive losses on opposite sides enforce a 45-min pause).
3. Resistance Rejection / Price Level Memory (+/- 5.0 pts of a failed trade within 45 min).
Strictly adheres to NO TIME-WINDOW FILTERS policy.
"""
import pytest
from datetime import datetime
from apex import config
from apex.engine import conductor as cond


def test_daily_max_drawdown_circuit_breaker():
    day = "2026-11-20"
    m = {"book": "t28_fill"}
    trade = {"key": "NIFTY|OPT|2026-11-26|23300|CE", "strike": 23300, "trigger_t": 1795494600.0, "spot_in": 23350.0}

    # 1. Healthy account: capital at Rs 90,000 (-10% loss) -> Admitted
    closed_healthy = [{"pnl_rs": -10000.0, "capital_after": 90000.0, "t_out": 1795494000.0, "key": "NIFTY|CE"}]
    assert cond.regime_admit(day, m, trade, closed=closed_healthy, now_s=1795494600.0) is None

    # 2. Breached account: capital at Rs 79,500 (> -20% loss) -> Refused by circuit breaker when enabled
    closed_breached = [{"pnl_rs": -20500.0, "capital_after": 79500.0, "t_out": 1795494000.0, "key": "NIFTY|CE"}]
    verdict = cond.regime_admit(day, m, trade, closed=closed_breached, now_s=1795494600.0, enforce_circuit_breakers=True)
    assert verdict is not None
    assert "daily max drawdown circuit breaker" in verdict
    assert "79500" in verdict


def test_directional_whipsaw_pause():
    day = "2026-11-20"
    m = {"book": "t28_fill"}
    trade = {"key": "NIFTY|OPT|2026-11-26|23300|CE", "strike": 23300, "trigger_t": 1795495000.0, "spot_in": 23350.0}

    # Two consecutive losses on OPPOSITE sides: Trade 1 CE loss, Trade 2 PE loss
    t_out_last = 1795494000.0
    closed_whipsaw = [
        {"pnl_rs": -5000.0, "capital_after": 95000.0, "t_out": 1795493000.0, "key": "NIFTY|CE"},
        {"pnl_rs": -6000.0, "capital_after": 89000.0, "t_out": t_out_last, "key": "NIFTY|PE"}
    ]

    # At 10 minutes (600s) after exit -> Still within 15 min (900s) pause -> Refused when circuit breakers enabled
    now_within = t_out_last + 600.0
    verdict = cond.regime_admit(day, m, trade, closed=closed_whipsaw, now_s=now_within, enforce_circuit_breakers=True)
    assert verdict is not None
    assert "whipsaw pause: dual-side losses" in verdict

    # At 20 minutes (1200s) after exit -> Outside 15 min pause -> Admitted
    now_after = t_out_last + 1200.0
    assert cond.regime_admit(day, m, trade, closed=closed_whipsaw, now_s=now_after, enforce_circuit_breakers=True) is None


def test_no_time_window_bias():
    """Verify that trades are admitted regardless of time of day (no clock heuristics)."""
    day = "2026-11-20"
    m = {"book": "t28_fill"}
    # Trade at 12:00 (midday) or 14:30 (late session) should NOT be rejected by clock time alone
    dt_1200 = datetime(2026, 11, 20, 12, 0, tzinfo=config.IST)
    trade_1200 = {"key": "NIFTY|OPT|2026-11-26|23300|CE", "strike": 23300, "trigger_t": dt_1200.timestamp(), "spot_in": 23350.0}
    assert cond.regime_admit(day, m, trade_1200, closed=[], now_s=dt_1200.timestamp()) is None

    dt_1430 = datetime(2026, 11, 20, 14, 30, tzinfo=config.IST)
    trade_1430 = {"key": "NIFTY|OPT|2026-11-26|23300|CE", "strike": 23300, "trigger_t": dt_1430.timestamp(), "spot_in": 23350.0}
    assert cond.regime_admit(day, m, trade_1430, closed=[], now_s=dt_1430.timestamp()) is None


def test_resistance_rejection_price_level_memory():
    day = "2026-11-20"
    m = {"book": "t28_fill"}
    t_exit = 1795494000.0

    # Trade 1 failed on CE at spot 23340.0
    closed_level = [{
        "pnl_rs": -5500.0,
        "capital_after": 94500.0,
        "t_out": t_exit,
        "key": "NIFTY|OPT|2026-11-26|23300|CE",
        "spot_in": 23340.0
    }]

    # Re-entering CE at spot 23342.0 (within 2 pts of failed trade at 23340) -> Refused
    trade_near = {
        "key": "NIFTY|OPT|2026-11-26|23300|CE",
        "strike": 23300,
        "trigger_t": t_exit + 600.0,
        "spot_in": 23342.0
    }
    verdict = cond.regime_admit(day, m, trade_near, closed=closed_level, now_s=t_exit + 600.0)
    assert verdict is not None
    assert "level rejection" in verdict
    assert "within 5pts" in verdict

    # Re-entering CE at spot 23365.0 (> 5 pts away, true breakout) -> Admitted
    trade_far = {
        "key": "NIFTY|OPT|2026-11-26|23300|CE",
        "strike": 23300,
        "trigger_t": t_exit + 600.0,
        "spot_in": 23365.0
    }
    assert cond.regime_admit(day, m, trade_far, closed=closed_level, now_s=t_exit + 600.0) is None

    # Re-entering PE at spot 23342.0 (opposite direction) -> Admitted
    trade_opp = {
        "key": "NIFTY|OPT|2026-11-26|23300|PE",
        "strike": 23300,
        "trigger_t": t_exit + 600.0,
        "spot_in": 23342.0
    }
    assert cond.regime_admit(day, m, trade_opp, closed=closed_level, now_s=t_exit + 600.0) is None


def test_dynamic_early_scratch_cushion_execution():
    """Verify in-trade dynamic cushion floor ratchets to +0.5% at +4.5% peak gain."""
    from apex.engine import paper

    class DummyBook:
        name = "t28_fill_unit_test"
        p = {
            "prem_hard_stop": 7.0,
            "gt_arm_pct": 20.0,
            "gt_keep": 0.8,
            "gt_smooth_s": 1.0,
            "be_early_arm_pct": 4.5,
            "be_early_floor_pct": 0.5,
            "be_arm_pct": 8.0,
            "be_floor_pct": 2.0,
        }

    book = DummyBook()
    pos = {"entry": 100.0, "t_in": 1000.0}
    ctx = {"now_s": 1001.0}
    o = {"age": 0.1}

    # 1. Price rises to 105.0 (+5.0% gain, past 4.5% early cushion threshold)
    r1 = paper._hard_stop_gain_trail(book, ctx, pos, 105.0, o)
    assert r1 is None
    assert pos.get("earned_floor_pct") == 0.5
    assert pos.get("earned_floor_kind") == "EARLY_CUSHION"

    # 2. Price falls back to 100.4 (+0.4% gain, under +0.5% floor) -> Exits with EARLY_CUSHION!
    ctx["now_s"] = 1003.0
    r2 = paper._hard_stop_gain_trail(book, ctx, pos, 100.4, o)
    assert r2 is not None
    assert "EARLY_CUSHION" in r2
    assert "+0.4 %" in r2

    # 3. For a trade that reaches +9.0%, it ratchets to BREAKEVEN (+2.0% floor)
    pos2 = {"entry": 100.0, "t_in": 2000.0}
    ctx["now_s"] = 2001.0
    r3 = paper._hard_stop_gain_trail(book, ctx, pos2, 109.0, o)
    assert r3 is None
    assert pos2.get("earned_floor_pct") == 2.0
    assert pos2.get("earned_floor_kind") == "BREAKEVEN"
