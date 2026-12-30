"""30 Dec 2026 (owner: "Build the shadow"; docs/246): conductor_cp, "climb out, then protect", constructed quotes only.

It buys exactly what the live pair buys. Only the sale differs, chosen from the account's own day at the purchase: day at
+5 % or more = sell at +8 %; day below zero = the smallest of +5, +8, +10, +15 % that lifts the day to +1 %; otherwise
the source book's own exit. A stop at 10 % under the price paid always applies, and the source's own exit still counts."""
import pytest

from apex import config
from apex.conductor import rounds
from apex.engine import conductor, learning, paper, summit_readiness, truefill
from tests.test_pair_24dec import ORB, PULL, Desk

NAME, DAY, BEFORE = "conductor_cp", "2026-12-31", "2026-12-30"


def desk(tmp_path, day_pct=0., name=NAME, day=DAY):
    d = Desk(tmp_path, name, day)
    d.cb.capital = config.START_CAPITAL * (1. + day_pct / 100.)
    return d


def net_pct(d, px):
    """what a sale of the whole position at px returns on the money paid, after both charges."""
    from apex.engine.summit_entry import fees
    p = d.cb.pos
    cost = p["fill_entry"] * p["qty"]
    return 100. * ((px * p["qty"] - cost) - p["buy_fee"] - fees(p["qty"], px * p["qty"], False, d.day)) / cost


def price_for(d, pct):
    paid = d.cb.pos["fill_entry"]
    return next(p / 20 for p in range(int(paid * 20), int(paid * 40)) if net_pct(d, p / 20) >= pct)


# ── the goal ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("day_pct,goal", [
    (0., None), (4.99, None), (5., 8.), (30., 8.), (-.01, 5.), (-3.8, 5.), (-3.9, 8.), (-6.4, 8.), (-6.5, 10.),
    (-8.1, 10.), (-8.3, 15.), (-12.1, 15.), (-12.3, None), (-40., None)])
def test_the_goal_when_all_the_money_is_in(day_pct, goal):
    assert conductor.climb_goal(1e5 * (1 + day_pct / 100), 1e5 * (1 + day_pct / 100)) == goal


def test_the_goal_is_the_money_the_position_can_really_bring_back():
    """whole lots leave some cash idle: +5 % on Rs 80,000 is not +5 % on the day."""
    assert conductor.climb_goal(97_000., 97_000.) == 5. and conductor.climb_goal(97_000., 75_000.) == 8.


@pytest.mark.parametrize("bad", [None, float("nan"), "x", 0.])
def test_an_unreadable_figure_means_the_books_own_exit(bad):
    assert conductor.climb_goal(bad, 90_000.) is None and conductor.climb_goal(97_000., bad) is None


# ── the sale ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("day_pct,goal", [(6., 8.), (-3., 5.)])
@pytest.mark.parametrize("book", [PULL, ORB])
def test_sells_the_whole_position_at_the_goal_after_charges(tmp_path, day_pct, goal, book):
    d = desk(tmp_path, day_pct)
    p = d.take(book)
    assert p["day_goal"] == goal and p["exit_plan"] == "source" and p["true_fill"]
    assert d.rows("management")[-1]["day_goal"] == goal
    px = price_for(d, goal)
    d.quote(160., px - .05, book=book)
    assert d.step() is None and d.cb.pos
    d.quote(161., px, book=book)
    kind, t = d.step()
    assert kind == "exit" and t["reason"].startswith(f"TARGET (+{goal:g} %") and t["fill_exit"] == px
    assert t["fill_out"] == truefill.SWEEP and t["net_rs"] / (t["fill_entry"] * t["qty"]) >= goal / 100 - 1e-4
    assert d.books[book].pos is not None                    # the source book keeps its own trade
    assert d.rows("exit")[-1]["net_rs"] == t["net_rs"]


def test_a_quiet_day_has_no_target_and_leaves_with_its_book(tmp_path):
    d = desk(tmp_path)
    assert d.take(PULL)["day_goal"] is None
    d.quote(160., 160.)
    assert d.step() is None and d.cb.pos
    d.source_exit(PULL, 160.)
    assert d.step()[1]["reason"] == "TEST source exit"


@pytest.mark.parametrize("day_pct", [6., -3.])
def test_the_books_own_exit_still_sells_before_the_goal(tmp_path, day_pct):
    d = desk(tmp_path, day_pct)
    d.take(PULL)
    d.quote(160., 101.)
    d.source_exit(PULL, 101.)
    assert d.step()[1]["reason"] == "TEST source exit" and d.cb.pos is None


@pytest.mark.parametrize("day_pct", [0., 6., -3., -20.])
def test_the_ten_per_cent_stop_is_always_there(tmp_path, day_pct):
    d = desk(tmp_path, day_pct)
    paid = d.take(PULL)["fill_entry"]
    d.quote(160., round(paid * .9 + .1, 2))
    assert d.step() is None and d.cb.pos
    d.quote(161., round(paid * .9 - .05, 2))
    kind, t = d.step()
    assert kind == "exit" and t["reason"].startswith("STOP (-10 %") and t["net_rs"] < 0 and d.books[PULL].pos


def test_junk_stale_or_frozen_prices_never_sell(tmp_path):
    d = desk(tmp_path, 6.)
    d.take(PULL)
    d.quote(160., 5., last=100.)                            # a resting junk order
    assert d.step() is None
    for px in (60., 150.):
        d.quote(161., px)
        d.q["age"] = 60.
        assert d.step() is None
        d.quote(162., px)
        d.ctx["blackout"] = {"on": True}
        assert d.step() is None
        d.ctx.pop("blackout")
    assert d.cb.pos


def test_the_target_needs_the_whole_quantity_on_the_book(tmp_path):
    d = desk(tmp_path, 6.)
    d.take(PULL)
    d.quote(160., 125.)
    d.ctx["entry_snap"].update(bpx=[[125., 60.]], bq=[[65, 5000]], bqty=[65])
    assert d.step() is None and d.cb.pos


def test_after_an_early_sale_the_same_trade_is_not_bought_again_but_a_new_signal_is(tmp_path):
    d = desk(tmp_path, 6.)
    d.take(PULL)
    d.quote(160., 130.)
    assert d.step()[0] == "exit"
    d.quote(161., 130.)
    assert d.step() is None and d.cb.pos is None and not d.cb.ctl.get("owner")
    d.ctx["now_s"] = 200.
    d.fire(ORB)
    assert d.step()[0] == "owner"


def test_a_restart_in_mid_trade_keeps_the_goal(tmp_path):
    d = desk(tmp_path, -3.)
    d.take(PULL)
    d.cb = paper.Book.from_json(d.cb.to_json())
    d.c = conductor.comparison_conductor(DAY, list(config.VARIANTS), NAME, config.VARIANTS[NAME])
    d.c.log_dir = str(tmp_path)
    d.quote(160., price_for(d, 5.))
    assert d.step()[1]["reason"].startswith("TARGET (+5 %")


# ── same purchases as the live pair; nothing else moves ─────────────────────────────────────────────────────────────
def test_it_takes_what_the_pair_takes_in_the_same_order(tmp_path):
    a, b = desk(tmp_path), desk(tmp_path, name="conductor")
    assert [m["book"] for m in a.c.members] == [m["book"] for m in b.c.members] == [PULL, ORB]
    for d in (a, b):
        d.fire(ORB)
        d.fire(PULL)
        d.step()
        assert d.cb.ctl["owner"]["book"] == PULL
        d.fill(PULL)
    assert [a.cb.pos[k] for k in ("key", "qty", "fill_entry")] == [b.cb.pos[k] for k in ("key", "qty", "fill_entry")]
    assert "day_goal" not in b.cb.pos


def test_the_live_pair_gets_no_goal_and_no_stop_of_its_own(tmp_path):
    d = desk(tmp_path, 6., name="conductor")
    paid = d.take(PULL)["fill_entry"]
    for now, px in ((160., 150.), (161., round(paid * .8, 1))):
        d.quote(now, px)
        assert d.step() is None and d.cb.pos


def test_no_books_before_its_first_day(tmp_path):
    d = desk(tmp_path, day=BEFORE)
    d.fire(PULL)
    assert d.c.members == [] and d.step() is None and d.cb.pos is None
    assert config.CLIMB_FROM in d.c.describe()[0]


def test_registration_is_dated_and_leaves_the_round_alone():
    assert config.CLIMB_SHADOWS == (NAME,) and config.CLIMB_FROM == DAY and not config.validate()
    p = config.VARIANTS[NAME]
    assert p["conductor"] and p["shadow_policy"] == "cp" and p["twin"] and NAME in learning.SHADOW_ACCOUNTS
    assert NAME not in config.live_books(BEFORE) + config.panel_books(BEFORE)
    assert NAME in config.live_books(DAY) and config.panel_books(DAY)[-1] == NAME
    for day in (BEFORE, DAY):
        assert set(config.live_books(day)) == set(summit_readiness.account_sources(day)) == set(config.panel_books(day)) | set(config.SUMMIT_LIVE_BOOKS)
    assert NAME not in rounds.ROUNDS[0]["challengers"] and config.PAIR_LABELS[NAME] != NAME
    assert conductor.live_conductor(DAY, list(config.VARIANTS), log_dir="").policy == "pair"


@pytest.mark.parametrize("day,shown", [(BEFORE, False), (DAY, True)])
def test_the_nightly_scorecard_lists_it_from_its_first_day(tmp_path, day, shown):
    from apex.conductor import scorecard
    assert (NAME in [r["account"] for r in scorecard.build(day, str(tmp_path))["today"]]) is shown
