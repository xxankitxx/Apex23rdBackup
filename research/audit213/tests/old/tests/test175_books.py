"""Generated dispatch checks. No session, file logging, registry or market input."""
from copy import deepcopy
from datetime import datetime, timezone
import json

import pytest

from apex import config
from apex.engine import conductor, paper


DAY = "2026-12-22"


def context():
    return dict(now_dt=datetime(2026, 12, 22, 11, tzinfo=config.IST), w0="2026-12-29",
                now_s=10000., spot=1095., spot_lo=1010., spot_hi=1100., spot_age=.1,
                day=dict(range_on=False, range_since=9400., hi=1111., lo=991.),
                pb=dict(ok=True, rng=100., hi=1100., lo=1000., d=1, pbx=1090., ext_t=9600.),
                _step_cache={"counts": [0, 0]})


def compare(fn, book, ctx):
    control = deepcopy(book)
    expected = fn(control, dict(ctx, _step_cache=None))
    actual = fn(book, ctx)
    assert actual == expected
    assert vars(book) == vars(control)
    assert ctx["_step_cache"]["counts"] == [0, 0]
    return actual


def test_spot_range_is_separate_from_this_books_cancellation():
    ctx = context()
    b = paper.Book("one", config.VARIANTS["spot_dc12_t12"], DAY)
    fn = paper.evaluate_spot_breakout
    first = compare(fn, b, ctx)
    b.ctl["rt"] = dict(d=1, L=1100., t=ctx["now_s"] - 10., ext=False)
    assert compare(fn, b, ctx)[1] == first[1] + "; level 1100.0 lost by 5.0 pts, break cancelled"
    assert "rt" not in b.ctl and compare(fn, b, ctx) == first
    for key, value in [("spot", 1094.), ("spot_hi", 1101.), ("spot_lo", 1001.)]:
        ctx[key] = value
        compare(fn, b, ctx)
    b.p["spot_dc"] = 240
    assert "4-min" in compare(fn, b, ctx)[1]
    ctx["spot"] = 1102.
    compare(fn, b, ctx)
    assert b.ctl["rt"]["L"] == 1101.


def test_cached_pullback_text_keeps_per_book_gates_and_consumes_trigger_once():
    ctx = context()
    b = paper.Book("two", config.VARIANTS["spot_dual_rg"], DAY)
    fn = paper.evaluate_pullback
    assert "waiting for a pullback" in compare(fn, b, ctx)[1]
    compare(fn, b, ctx)
    for key, value in [("lo", 1001.), ("hi", 1101.), ("rng", 101.)]:
        ctx["pb"][key] = value
        compare(fn, b, ctx)
    b.p.update(pb_zone_lo=.48, pb_zone_hi=.73)
    assert "48-73 %" in compare(fn, b, ctx)[1]
    b.p["pb_gap_block_s"] = 10
    b.ctl["gap_last"] = {"s": 9100., "e": 9300.}
    assert "data gap" in compare(fn, b, ctx)[1]
    b.ctl.clear()
    ctx["pb"].update(d=-1, pbx=1010.)
    ctx["spot"] = 1010.
    assert compare(fn, b, ctx)[1].startswith("PE impulse")
    ctx["spot"] = 1062.
    assert compare(fn, b, ctx)[0]
    assert "already traded" in compare(fn, b, ctx)[1]


def test_range_reason_refreshes_day_reading_and_timezone(monkeypatch):
    ctx = context()
    b = paper.Book("three", config.VARIANTS["spot_dual_rg"], DAY)
    fn = paper.evaluate_pullback
    ctx["day"]["range_on"] = True
    for change in ({}, {}, {"range_since": 9800.}, {"lo": 981.}, {"hi": 1121.}):
        ctx["day"].update(change)
        assert compare(fn, b, ctx)[1].startswith("range mode")
    monkeypatch.setattr(config, "IST", timezone.utc)
    compare(fn, b, ctx)
    b.p["range_gate"] = False
    assert "waiting for a pullback" in compare(fn, b, ctx)[1]


def test_signed_zero_and_nonstandard_formatting_do_not_share_explanations():
    b = paper.Book("four", config.VARIANTS["spot_dc12_t12"], DAY)
    ctx = context()
    ctx.update(spot=0., spot_lo=-1., spot_hi=1.)
    fn = paper.evaluate_spot_breakout
    compare(fn, b, ctx)
    ctx["spot"] = -0.
    assert compare(fn, b, ctx)[1].startswith("spot -0.0 ")

    class Reading(float):
        def __format__(self, spec):
            return self.text

    ctx["spot"] = Reading(0.)
    for word in ("alpha", "beta"):
        ctx["spot"].text = word
        assert compare(fn, b, ctx)[1].startswith(f"spot {word} ")


def test_gain_trail_reduces_the_exact_fresh_window_in_order(monkeypatch):
    monkeypatch.setattr(paper, "_GT_BUF", {})
    b = paper.Book("active", dict(gt_arm_pct=5., gt_keep=.7, gt_smooth_s=30.), DAY)
    pos = dict(t_in=0., entry=100.)
    window = []
    for i in range(605):
        now = i * .1
        px = 111. + i * .00031 if i < 400 else 99.
        window.append((now, px))
        window = [row for row in window if row[0] >= now - 30.]
        g = 100. * (sum(row[1] for row in window) / len(window) / pos["entry"] - 1.)
        if not i or g > peak + 1e-4:
            peak = g
        out = paper._hard_stop_gain_trail(b, {"now_s": now}, pos, px, {"age": .1})
        assert paper._GT_BUF[(b.name, id(pos), 0.)] == window
        assert pos["gt_peak_raw"] == peak
        assert pos["earned_floor_pct"] == peak * .7
        assert bool(out) == (g <= peak * .7)
    assert out.startswith("TRAIL")


def account(monkeypatch):
    bs = {k: paper.Book(k, {}, DAY) for k in ("cb", "early", "late")}
    c = conductor.Conductor(DAY, list(bs), pool={}, name="cb", log_dir="")
    c.members = [dict(book="early"), dict(book="late")]
    rows = []
    c.log_dir = "memory"
    def flush():
        rows.append([json.loads(line) for line in c._rows])
        c._rows = []
    monkeypatch.setattr(c, "_flush", flush)
    return c, bs, rows


def test_idle_account_retries_every_step_and_keeps_minute_cadence(monkeypatch):
    c, bs, rows = account(monkeypatch)
    monkeypatch.setattr(conductor.rules, "register_rules", lambda: pytest.fail("no trigger"))
    ctx = context()
    for dt, blackout in [(0., False), (59.99, False), (60., False), (60.1, True), (60.2, False)]:
        ctx.update(now_s=10000.+dt, blackout={"on": blackout})
        assert c.step(bs["cb"], bs, ctx) is None
        assert not c._in_step
    assert [len(batch) for batch in rows] == [1, 0, 1, 1, 1]
    assert all(row["event"] == "flat" for batch in rows for row in batch)
    assert rows[3][0]["why"] == "flat: data blackout"


def test_waiting_takeover_fills_in_priority_order_with_new_trigger(monkeypatch):
    c, bs, rows = account(monkeypatch)
    monkeypatch.setattr(conductor.rules, "register_rules", lambda: {})
    monkeypatch.setattr(conductor.rules, "_REG", {})
    ctx = context()
    pe = dict(t=9999., key="early", delta_in=1.)
    cb = bs["cb"]
    cb.ctl["takeover_wait"] = [(c.members[0], pe)]
    bs["early"].ctl["pending_entry"] = pe
    assert c.step(cb, bs, ctx) is None
    assert cb.ctl["takeover_wait"] == [(c.members[0], pe)]
    bs["early"].ctl.clear()
    ctx["now_s"] += .1
    bs["early"].pos = dict(trigger_t=9999., t_in=ctx["now_s"], entry=100., key="early")
    bs["late"].ctl["pending_entry"] = dict(t=ctx["now_s"], key="late", delta_in=1.)
    kind, pos = c.step(cb, bs, ctx)
    assert kind == "entry" and pos["src"] == "early"
    assert "takeover_wait" not in cb.ctl
    assert [r["event"] for r in rows[-1]] == ["lost_priority", "owner", "entry"]
    assert rows[-1][0]["book"] == "late"
