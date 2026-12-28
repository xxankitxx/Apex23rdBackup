"""Synthetic checks for paper entry gates and per-step expiry decisions."""
from datetime import datetime

import pytest

from apex import config
from apex.engine import paper


DAY = "2026-12-21"


def _ctx():
    now = datetime(2026, 12, 21, 11, 30)
    return dict(now_dt=now, now_s=1000, w0=DAY, _entry_clock=paper.entry_clock(now, DAY),
                kill=False, episode=None, domino={}, spot=106., spot_hi=105., spot_lo=95., spot_age=0.)


def test_daily_rules_change_with_same_clock(monkeypatch):
    ctx = _ctx()
    b = paper.Book("test", {}, DAY)
    b.trades = [dict(ret_pct=-1., t_out=970)]
    for name, value in dict(DAILY_LOSS_STOP_PCT=0., LOSS_STREAK_N=0, LOSS_STREAK_PAUSE_S=90,
                            MAX_ENTRIES_PER_DAY=0, EXPIRY_ENTRY_END=None).items():
        monkeypatch.setattr(config, name, value)
    assert paper._daily_brake(b, ctx) == ""
    config.LOSS_STREAK_N = config.MAX_ENTRIES_PER_DAY = 1
    config.EXPIRY_ENTRY_END = (11, 30)
    assert paper._daily_brake(b, ctx) == "pause: 1 losses in a row, 1 min left"
    b.p["no_streak_pause"] = True
    assert paper._daily_brake(b, ctx) == "DAILY STOP: 1 entries taken today (limit)"
    b.p["no_trade_cap"] = True
    assert paper._daily_brake(b, ctx) == "expiry day: no new entries after 11:30"
    b.p["expiry_window_exempt"] = True
    assert paper._daily_brake(b, ctx) == ""
    b.capital = config.START_CAPITAL / 2
    b.p["day_stop_pct"] = 20.
    assert paper._daily_brake(b, ctx).startswith("DAILY STOP: book is -50.0")
    b.name = config.CONTROLS[0]
    assert paper._daily_brake(b, ctx) == ""
    ctx["kill"] = True
    assert paper._daily_brake(b, ctx).startswith("KILL switch")


@pytest.mark.parametrize("change", ["same", "date", "expiry", "absent"])
def test_dual_retest_validates_step_clock(change):
    ctx = _ctx()
    b = paper.Book("test", config.VARIANTS["spot_dual"], DAY)
    if change == "date":
        ctx["now_dt"] = ctx["now_dt"].replace(day=22)
    if change == "expiry":
        ctx["w0"] = "2026-12-22"
    if change == "absent":
        del ctx["_entry_clock"]
    fire, why = paper.evaluate_spot_breakout(b, ctx)
    assert not fire
    if change in ("same", "absent"):
        assert why.startswith("CE armed") and b.ctl["rt"]["L"] == 105.
        b.p["spot_expiry_end"] = (11, 30)
        assert paper.evaluate_spot_breakout(b, ctx) == (False, "expiry day: spot breakout stops at 11:30")
        assert "rt" not in b.ctl
    else:
        assert why == "45-min spot window warming" and "rt" not in b.ctl


def test_rearm_and_gap_tracking_before_position_and_cooldown(monkeypatch):
    b = paper.Book("test", dict(momentum=True, pb_gap_block_s=10), DAY)
    ctx = _ctx()
    ctx.update(blackout={"on": True}, kill=True, straddle_watch={"legs": {"CE": {"chg5": -1}}})
    b.ctl["armed"] = dict(CE=False, PE=False)
    b.pos = {}
    assert paper.evaluate_entry(b, ctx, []) == (False, "in position")
    assert b.ctl["armed"] == dict(CE=True, PE=False)
    assert b.ctl["gap_s"] == 1000
    b.pos = None
    b.last_exit_s = 1000
    ctx.update(now_s=1010, blackout={})
    monkeypatch.setattr(config, "REENTRY_COOLDOWN_S", 11)
    assert paper.evaluate_entry(b, ctx, []) == (False, "cool-down: 1 s after the last exit")
    assert b.ctl["gap_last"] == dict(s=1000., e=1010.)
    config.REENTRY_COOLDOWN_S = 10
    assert paper.evaluate_entry(b, ctx, [])[1].startswith("KILL switch")
