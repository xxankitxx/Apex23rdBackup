"""Unit tests verifying all repairs requested in docs 71 and 72:
1. Monotonic ratchet in council stall floor (c20_9x / c20_9y).
2. Direct parameter wiring into normal leaders (t28_fill and t28_fwd).
3. Monotonic ratchet and stall lock in paper.py _hard_stop_gain_trail.
4. Parity between live Conductor.admit and default account_sim.simulate.
5. Deduplication of shadow_members('regime', ...).
"""
import pytest
from datetime import datetime
from apex import config
from apex.engine import conductor as cond, paper
from apex.engine.council.c20_9y import Strategy
from apex.conductor import account_sim


def test_council_floor_monotonic_ratchet():
    """Doc 71 P2: Verify that reaching a new high NEVER loosens an earned stall floor."""
    s = Strategy()
    # Peak at 120 (gain +20% on entry 100), stalled 120s -> STALL_LOCK arms at 111.0
    s._curr_i, s.pb_i = 120, 0
    fl_before, kind_before = s._floor(100.0, 0.20, False)
    assert kind_before == "STALL_LOCK"
    assert fl_before == pytest.approx(111.0)

    # One second later, new peak at 121 (gain +21%) -> floor must remain >= 111.0
    s._curr_i, s.pb_i = 121, 121
    fl_after, kind_after = s._floor(100.0, 0.21, False)
    assert fl_after >= fl_before, f"Floor loosened from {fl_before} to {fl_after}!"
    assert fl_after == pytest.approx(111.0)
    assert kind_after == "STALL_LOCK"


def test_t28_normal_leaders_have_sweet_spot_exits():
    """Doc 71 P1: Verify that t28_fill and t28_fwd actually carry the sweet-spot exit parameters."""
    for name in ("t28_fill", "t28_fwd"):
        v = config.VARIANTS[name]
        assert v.get("be_arm_pct") == 8.0, f"{name} missing be_arm_pct=8.0"
        assert v.get("be_floor_pct") == 2.0, f"{name} missing be_floor_pct=2.0"
        assert v.get("stall_time_s") == 120, f"{name} missing stall_time_s=120"
        assert v.get("stall_lock_pct") == 0.55, f"{name} missing stall_lock_pct=0.55"


def test_paper_hard_stop_gain_trail_ratchet():
    """Doc 71 P1: Verify that paper._hard_stop_gain_trail enforces BE lock and monotonic stall lock."""
    class MockBook:
        def __init__(self, name, p):
            self.name = name
            self.p = p

    book = MockBook("t28_fill", {
        "prem_hard_stop": 15.0,
        "gt_arm_pct": 20.0,
        "gt_keep": 0.8,
        "gt_smooth_s": 1.0,
        "be_arm_pct": 8.0,
        "be_floor_pct": 2.0,
        "stall_time_s": 120,
        "stall_lock_pct": 0.55
    })
    ctx = {"now_s": 1000.0}
    pos = {"entry": 100.0, "t_in": 1000.0, "key": "OPT_KEY"}
    o = {"age": 0.1}

    # At +5%, no exit
    r = paper._hard_stop_gain_trail(book, ctx, pos, 105.0, o)
    assert r is None
    assert pos.get("earned_floor_pct") is None

    # At +10% at t=1005 (beyond 1s smoothing window): arms breakeven floor at +2%
    ctx["now_s"] = 1005.0
    r = paper._hard_stop_gain_trail(book, ctx, pos, 110.0, o)
    assert r is None
    assert pos.get("earned_floor_pct") == 2.0

    # At +15% at t=1010 (below gt_arm_pct=20, so TRAIL is not armed)
    ctx["now_s"] = 1010.0
    r = paper._hard_stop_gain_trail(book, ctx, pos, 115.0, o)
    assert r is None
    assert pos.get("earned_floor_pct") == 2.0

    # Stalled for 120s at t=1130 (120s after peak at 1010)
    ctx["now_s"] = 1130.0
    r = paper._hard_stop_gain_trail(book, ctx, pos, 114.0, o)
    # Stall floor is 15 * 0.55 = 8.25% -> earned_floor_pct ratchets from 2.0% to 8.25%
    assert pos.get("earned_floor_pct") == pytest.approx(8.25)

    # Reaching new peak at +16% at t=1135: earned floor must NOT drop back to 2%
    ctx["now_s"] = 1135.0
    r = paper._hard_stop_gain_trail(book, ctx, pos, 116.0, o)
    assert pos.get("earned_floor_pct") == pytest.approx(8.25)

    # Gain drops to +8.0% (below 8.25% stall floor): triggers STALL_LOCK exit
    ctx["now_s"] = 1140.0
    r = paper._hard_stop_gain_trail(book, ctx, pos, 108.0, o)
    assert r is not None and "STALL_LOCK" in r


def test_live_offline_regime_parity():
    """Doc 71 P1: Verify that live Conductor.admit and account_sim.simulate agree on 2026-11-21+."""
    day = "2026-11-24"
    t = datetime(2026, 11, 24, 10, tzinfo=config.IST).timestamp()
    trade = dict(key="NIFTY|OPT|2026-12-01|25500|CE", trigger_t=t, t_in=t + 1, t_out=t + 60,
                 entry=100.0, exit=110.0, delta_in=0.55, ret_pct=10.0)
    synthetic = {"c20_9y": {"trades": [trade]}}
    pool = cond.load_pool()
    live = cond.Conductor(day, list(config.VARIANTS), pool=pool)

    # Live refuses normal day c20 trigger
    live_msg = live.admit({"book": "c20_9y"}, trade, None, synthetic, {})
    assert live_msg == "regime: normal session trades t28 duo only"

    # Default offline simulator must ALSO refuse it (0 trades taken)
    sim_res = account_sim.simulate({day: synthetic}, pool)
    assert sim_res[day]["n"] == 0, f"Simulator took {sim_res[day]['n']} trades when live refused it!"


def test_shadow_regime_members_no_duplicates():
    """Doc 71 P2: Verify that shadow_members('regime', ...) never duplicates active roster books."""
    pool = cond.load_pool()
    order = {n: i for i, n in enumerate(config.VARIANTS)}
    members = sorted(cond.active_entries(pool, "2026-11-21"), key=lambda m: cond.priority_key(m, order))
    shadow_m = cond.shadow_members("regime", members, order, "2026-11-21", "conductor_rg")
    books = [m["book"] for m in shadow_m]
    assert len(books) == len(set(books)), f"Duplicate members in shadow regime pool: {books}"
    assert books == ["c20_9y", "t28_fill", "t28_fwd"]
