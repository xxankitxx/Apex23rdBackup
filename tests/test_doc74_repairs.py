"""Targeted regression tests for Doc 74 audit findings (21 Nov 2026).
Verifies:
1. Retest-filler (pos['fill']=True) exit path evaluates sweet-spot breakeven and stall trailing.
2. Constant-price unrounded peak gain prevents stall timer from resetting every second.
3. Exit reason strings reflect current price at execution, not stale arming price.
4. Pre-21 Nov council floor restores bit-exact historical behavior (no stall lock on older dates).
5. Fastlab sweet_normal floor and live council floor have exact mathematical parity.
6. Conductor._follow mirrors earned_floor_pct and gt_peak_t to account position.
7. Voice._hold delivers earned_floor_pct, stall_s, exit_pending, and held_s.
8. Voice._lead selects eligible normal-session book (t28_fill) instead of c20_9y.
9. Decision commentary floor wording does not make untrue assertions about price guarantees.
10. Generic account_sim.simulate_day does not leak main-account regime policy when admit=None.
11. Strategy restart recovers council earned floor and kind from pos.
"""
from datetime import datetime
from types import SimpleNamespace
import copy
import pytest

from apex import config, fastlab
from apex.engine import paper, conductor
from apex.engine.council import LiveDay
from apex.engine.council.c20_9x import Strategy as C20_9x_Strategy
from apex.engine.voice import Voice
from apex.engine.decision_commentary import paragraph
from apex.conductor.account_sim import simulate_day, simulate


def test_retest_filler_exit_path():
    day = "2026-11-24"
    now = datetime(2026, 11, 24, 10, tzinfo=config.IST)
    t = now.timestamp()
    key = "NIFTY|OPT|2026-12-01|25000|CE"
    book = paper.Book("t28_fill", config.VARIANTS["t28_fill"], day)
    pos = dict(
        key=key, id=1, entry=100.0, t_in=t, dir=1, fut_in=25000.0, best=25000.0,
        peak_pts=0.0, worst_pts=0.0, fill=True, expiry="2026-12-01", rr="CE", strike=25000, lots=15
    )
    book.pos = pos
    ctx = dict(now_s=t, now_dt=now, fut=25000.0, spot=25000.0, domino={"z": 0}, by_key={})

    # Step 1: price goes to 109 (+9% -> arms BE floor at +2%)
    ctx["now_s"] = t
    ctx["by_key"][key] = dict(id=1, ltp=109.0, bid=108.95, ask=109.05, age=0.1)
    paper.check_exit(book, ctx)
    assert pos.get("earned_floor_pct") == 2.0
    assert pos.get("pending") is None

    # Step 2: price drops to 101 (+1% -> below BE floor of +2% -> triggers exit)
    ctx["now_s"] = t + 40
    ctx["by_key"][key] = dict(id=1, ltp=101.0, bid=100.95, ask=101.05, age=0.1)
    paper.check_exit(book, ctx)
    assert pos.get("pending") is not None
    assert "BREAKEVEN" in pos["pending"]["reason"]
    assert "now +1.0 %" in pos["pending"]["reason"]


def test_constant_fresh_price_stall_timer():
    b = SimpleNamespace(name="t28_fwd", p=config.VARIANTS["t28_fwd"])
    p = dict(entry=141.90, t_in=1000.0, key="rounding_test")

    # Feed 241 seconds of constant 162.00 (unrounded gain = 14.1649%)
    for second in range(241):
        paper._hard_stop_gain_trail(b, {"now_s": 1000.0 + second}, p, 162.0, {"age": 0.1})

    # gt_peak_t must stay at 1000.0 (the time the peak was established)
    assert p.get("gt_peak_t") == 1000.0
    assert p.get("gt_peak") == 14.16
    # After 120s stall, stall lock of 55% must arm: 14.1649% * 0.55 ~= 7.79%
    assert p.get("earned_floor_pct") == pytest.approx(14.164904862579286 * 0.55, rel=1e-3)


def test_historical_pre_gemini_floor_restoration():
    D = LiveDay("2026-11-20", "2026-11-23")
    strategy = C20_9x_Strategy()
    strategy._reset(D)
    strategy._curr_i, strategy.pb_i = 120, 0
    fl, kind = strategy._floor(100, 0.20, False)
    assert fl == 100.0
    assert kind == "BE_LOCK"


def test_fastlab_live_parity():
    fresh = C20_9x_Strategy()
    live_fl, live_kind = fresh._floor(100, 0.20, False)
    fastlab_fl = float(fastlab._floor(100, 0.20, "sweet_normal"))
    assert live_fl == pytest.approx(fastlab_fl)
    assert live_fl == 102.0
    assert live_kind == "BE_LOCK"


def test_follow_and_voice_hold_field_propagation():
    day = "2026-11-24"
    now = datetime(2026, 11, 24, 10, tzinfo=config.IST)
    t = now.timestamp()
    key = "NIFTY|OPT|2026-12-01|25000|CE"
    co = conductor.Conductor(day, list(config.VARIANTS))
    sourcepos = dict(
        key=key, id=1, entry=100.0, t_in=t, dir=1, fut_in=25000.0, best=25000.0,
        peak_pts=0.0, worst_pts=0.0, fill=False, expiry="2026-12-01", rr="CE", strike=25000, lots=15,
        src="t28_fwd", earned_floor_pct=8.25, gt_peak_t=t - 120,
        pending={"reason": "STALL_LOCK", "since": t}
    )
    account = SimpleNamespace(pos=copy.deepcopy(sourcepos))
    account.pos["src"] = "t28_fwd"
    ctx = dict(now_s=t + 40, now_dt=now, fut=25000.0, spot=25000.0, domino={"z": 0},
               by_key={key: dict(id=1, ltp=108.0, bid=107.95, ask=108.05, age=0.1)})

    co._follow(account, {"t28_fwd": SimpleNamespace(pos=sourcepos)}, ctx)
    assert account.pos.get("earned_floor_pct") == 8.25
    assert account.pos.get("gt_peak_t") == t - 120

    h = Voice()._hold(ctx, sourcepos, t + 40)
    assert h.get("earned_floor_pct") == 8.25
    assert h.get("stall_s") == 160
    assert h.get("exit_pending") is True
    assert h.get("held_s") == 40.0

    rendered = paragraph({"mode": "EXITING", "hold": h})
    assert "The earned exit threshold is +8.2 %" in rendered
    assert "Stall timer: 160 s elapsed since peak" in rendered


def test_normal_session_ui_lead():
    day = "2026-11-24"
    co = conductor.Conductor(day, list(config.VARIANTS))
    dummy_adapter = SimpleNamespace(strat=object())
    eng = SimpleNamespace(conductor=co, _council_ad={"c20_9y": dummy_adapter})
    lead_book, _ = Voice()._lead(eng)
    assert lead_book == "t28_fill"


def test_generic_simulator_no_leak():
    day = "2026-11-24"
    now = datetime(2026, 11, 24, 10, tzinfo=config.IST)
    t = now.timestamp()
    key = "NIFTY|OPT|2026-12-01|25000|CE"
    trade = dict(key=key, t_in=t + 1, t_out=t + 60, trigger_t=t, entry=100.0, exit=110.0, delta_in=0.55, ret_pct=10)
    members = [dict(book="c20_9y", rule=None, tier=1)]
    plain = conductor.Conductor(day, ["c20_9y"], pool={"entries": []}, name="custom_account")

    # Plain Conductor admits c20_9y
    admit_result = plain.admit(members[0], trade, None, {}, {})
    assert admit_result is None

    # Generic simulate_day with admit=None must NOT block it
    sim_res = simulate_day(day, {"c20_9y": {"trades": [trade]}}, members, {"c20_9y": 0})
    assert sim_res["n"] == 1


def test_strategy_restart_floor_recovery():
    # Simulate a position that already earned a stall floor before restart
    D = LiveDay("2026-11-24", "2026-12-01")
    pos = {
        "j": 0,
        "i_in": 100,
        "entry": 100.0,
        "peak_bid": 115.0,
        "pb_i": 100,
        "earned_floor_val": 108.25,
        "earned_floor_kind": "STALL_LOCK"
    }
    # New strategy instance simulating engine restart
    new_strat = C20_9x_Strategy()
    new_strat._reset(D)
    new_strat._inner(150, D, pos)

    # Must recover earned floor from pos
    assert new_strat._earned_floor == 108.25
    assert new_strat._earned_kind == "STALL_LOCK"


def test_council_big_runner_lock():
    b = SimpleNamespace(name="t28_fwd", p=config.VARIANTS["t28_fwd"])
    p = dict(entry=100.0, t_in=1000.0, key="runner_test")
    # Step 1: price runs up to 130 (+30% gain)
    paper._hard_stop_gain_trail(b, {"now_s": 1050.0}, p, 130.0, {"age": 0.1})
    assert p.get("earned_floor_pct") >= 21.0  # At least 70% of +30% peak gain
    assert p.get("earned_floor_kind") in ("RUNNER_LOCK", "TRAIL")

    # Step 2: price pulls back to 118 (+18%)
    # Floor is at 24.0% (80% keep) or 21.0% (70% runner lock), so at 118% it must trigger exit
    reason = paper._hard_stop_gain_trail(b, {"now_s": 1070.0}, p, 118.0, {"age": 0.1})
    assert reason is not None
    assert "kept" in reason and "+30.0 %" in reason


def test_council_fast_thrust_early_cushion():
    b = SimpleNamespace(name="t28_fwd", p=dict(config.VARIANTS["t28_fwd"], fast_thrust_pct=3.0, fast_thrust_arm=10.0, fast_thrust_s=60.0))
    p = dict(entry=100.0, t_in=1000.0, key="thrust_test")
    # Quick surge to +11% within 30 seconds
    paper._hard_stop_gain_trail(b, {"now_s": 1030.0}, p, 111.0, {"age": 0.1})
    assert p.get("earned_floor_pct") >= 3.0  # Accelerated BE cushion to at least +3%
    assert p.get("earned_floor_kind") == "BREAKEVEN"


def test_no_time_window_filtering():
    """Verify conductor does not reject trades solely due to time window (no clock heuristics)."""
    day = "2026-11-24"
    dt_midday = datetime(2026, 11, 24, 12, 15, tzinfo=config.IST)
    t_midday = dt_midday.timestamp()
    trade_chop = {
        "key": "NIFTY|OPT|2026-12-01|25000|CE",
        "t_in": t_midday,
        "trigger_t": t_midday,
        "weather_trig": {"mv300": 4.0, "mv1200": 8.0}
    }
    m = {"book": "t28_fill"}
    verdict = conductor.regime_admit(day, m, trade_chop)
    assert verdict is None
