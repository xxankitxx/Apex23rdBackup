"""
Tests for 100-Agent Council Advance Target Probability, Holding Conviction,
and Post-Entry Detailed Explanation Engine.
"""
import pytest
from apex.engine.trade_conviction import (
    compute_trade_conviction,
    get_live_holding_status,
)


def test_super_runner_conviction():
    ctx = {
        "spot": 23600.0,
        "fut": 23620.0,
        "regime": {"state": "TREND_EXPANSION"},
        "spot_hi": 23720.0,
        "spot_lo": 23500.0,
        "pb_trade": {"rng": 55.0},
        "pressure": {"fut_ofi": 0.85, "bid_depth": 70.0, "ask_depth": 30.0},
    }
    opt = {"strike": 23600, "rr": "CE", "ltp": 130.0, "delta": 0.54, "iv": 14.5}
    res = compute_trade_conviction(ctx, opt, None, "spot breakout R1")

    assert res["tier"] == "HIGH-SCORE"
    assert "CONDITIONAL" in res["directive"]
    assert res["p_10"] is None
    assert res["p_20"] is None
    assert res["p_30"] is None
    assert res["expected_peak"] is None
    assert "explanation" in res
    assert "thesis" in res["explanation"]
    assert "headroom" in res["explanation"]
    assert "order_flow" in res["explanation"]
    assert "holding_plan" in res["explanation"]


def test_stall_risk_conviction():
    ctx = {
        "spot": 23600.0,
        "fut": 23602.0,
        "regime": {"state": "RANGE_CHOP"},
        "spot_hi": 23610.0,
        "spot_lo": 23590.0,
        "pb_trade": {"rng": 10.0},
        "pressure": {"fut_ofi": -0.5, "bid_depth": 35.0, "ask_depth": 65.0},
    }
    opt = {"strike": 23600, "rr": "CE", "ltp": 85.0, "delta": 0.35, "iv": 11.5}
    res = compute_trade_conviction(ctx, opt, None, "fade chop")

    assert res["tier"] == "STALL-RISK"
    assert res["probability_status"] == "uncalibrated"
    assert res["p_20"] is None
    assert res["p_30"] is None


def test_live_holding_status_ratchets():
    pos = {
        "entry": 100.0,
        "peak_pct": 5.2,
        "conviction": {"directive": "HOLD FOR RUNNER", "tier": "SUPER-RUNNER"},
        "rules": {"floor_kind": "EARLY_CUSHION", "floor_px": 100.5},
    }
    st = get_live_holding_status(pos, 104.8)
    assert st["status_tag"] == "EARLY CUSHION ARMED (+0.5%)"
    assert st["status_tone"] == "cyan"

    assert "loss" in st["live_msg"] and "protected" not in st["live_msg"]

    # Test gross breakeven trigger
    pos["rules"] = {"floor_kind": "BREAKEVEN", "floor_px": 102.0}
    st = get_live_holding_status(pos, 109.0)
    assert st["status_tag"] == "BREAKEVEN TRIGGER (+2.0%)"

    # Test Runner Lock
    pos["rules"] = {"floor_kind": "RUNNER_LOCK", "floor_px": 122.0}
    pos["peak_pct"] = 28.5
    st = get_live_holding_status(pos, 125.0)
    assert st["status_tag"] == "SUPER-RUNNER TRAILING ACTIVE"
    assert st["status_tone"] == "green"

    # Test Stall Lock
    pos["rules"] = {"floor_kind": "STALL_LOCK", "floor_px": 107.5}
    st = get_live_holding_status(pos, 107.6)
    assert st["status_tag"] == "MOMENTUM STALLED"
    assert st["status_tone"] == "amber"


def test_open_trade_carries_conviction():
    from apex.engine.paper import Book, open_trade
    import datetime

    b = Book("champ", {"council": True, "be_early_arm_pct": 4.5, "be_early_floor_pct": 0.5}, "2026-11-21")
    b.capital = 200000.0
    ctx = {
        "now_s": 1000.0,
        "now_dt": datetime.datetime(2026, 11, 21, 10, 15, 0),
        "spot": 23500.0,
        "fut": 23510.0,
        "regime": {"state": "TREND_EXPANSION"},
        "advisors": [],
    }
    opt = {
        "key": "NIFTY26NOV23500CE",
        "id": 1,
        "strike": 23500,
        "rr": "CE",
        "expiry": "2026-11-26",
        "ltp": 150.0,
        "bid": 149.8,
        "ask": 150.2,
        "delta": 0.52,
        "iv": 13.8,
    }
    pos = open_trade(b, ctx, opt, "spot breakout")
    assert pos is not None
    assert "conviction" in pos
    assert "tier" in pos["conviction"]
    assert "p_10" in pos["conviction"]
    assert "p_20" in pos["conviction"]
    assert "p_30" in pos["conviction"]
    assert "directive" in pos["conviction"]
    assert "explanation" in pos["conviction"]
