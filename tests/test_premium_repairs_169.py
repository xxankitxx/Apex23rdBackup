"""Standalone constructed checks for the presentation calculation."""
from datetime import datetime
from math import isclose

from apex.engine.premium_plan import premium_plan, required_move


def test_delta_slope_stops_and_mirrors():
    for sign in (-1, 1):
        for target, points in [(18, 20), (40, 42)]:
            assert isclose(required_move(100, 100, sign*.8, .01, 0, 1, target), points)
        assert isclose(required_move(100, 100, sign*.8, 0, 0, 1, 40), 50)
    assert required_move(100, 100, True, .01, 0, 1, 40) is None


def test_contract_session_horizon_and_calendar_theta():
    opt = dict(id=7, rr="CE", bid=99., ask=100., delta=.5, gamma=.003, theta_min=-.025, iv=15.)
    ctx = dict(now_dt=datetime(2026, 12, 22, 15, 15), w0="2026-12-22",
               entry_greeks={7:dict(vega=4.)})
    plan = premium_plan(ctx, opt)
    assert plan["horizon_available"] and plan["remaining_min"] == 15
    assert isclose(plan["required_underlying_points"]["20"]["0.0"],
                   required_move(100, 99, .5, .003, -.025*375/1440, 4, 20))
    ctx["now_dt"] = datetime(2026, 12, 22, 15, 15, 1)
    late = premium_plan(ctx, opt)
    assert not late["horizon_available"]
    assert all(v is None for r in late["required_underlying_points"].values() for v in r.values())
    assert premium_plan(ctx, dict(opt, expiry="2026-12-29"))["horizon_available"]


def test_invalid_model_does_not_gain_confidence():
    opt = dict(rr="PE", bid=99., ask=100., delta=-.5, gamma=.003, theta_min=-.025, iv=.5, vega=4.)
    assert premium_plan({}, opt)["required_underlying_points"]["20"]["-1.0"] is None
    assert premium_plan({}, opt)["probability_status"] == "unavailable"
    for key, value in (("delta", .5), ("gamma", -.2), ("vega", 0.), ("theta_min", .02)):
        result = premium_plan({}, {**opt, key:value})
        assert key in result["missing"]
        assert result["required_underlying_points"]["20"]["0.0"] is None
