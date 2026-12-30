"""30 Dec 2026 (owner: "Build the shadow"; docs/245): conductor_ee and conductor_e50, constructed quotes only.

On an expiry session and the session before it, the account takes the day's FIRST Pullback or Opening range trade,
ignores that book's own exit, sells at +10 % after charges (conductor_e50 also at -50 % on the price paid) and is out
by 15:25. One trade a day; silent on every other day. The live pair and the Round 1 challengers are untouched."""
from datetime import datetime

import pytest

from apex import config
from apex.conductor import rounds
from apex.engine import conductor, learning, paper, summit_readiness, truefill
from tests.test_pair_24dec import ORB, PULL, Desk

EVE, EXPIRY, OTHER, BEFORE = "2027-01-04", "2027-01-05", "2026-12-31", "2026-12-29"
BOTH = ("conductor_ee", "conductor_e50")


def desk(tmp_path, name="conductor_ee", day=EVE, expiry=EXPIRY):
    d = Desk(tmp_path, name, day)
    key = f"NIFTY|OPT|{expiry}|25000|CE"
    d.q["key"] = key
    d.ctx["by_key"] = {key: d.q}
    d.pos0 = dict(d.pos0, key=key, expiry=expiry)
    d.key = key
    return d


def take(d, book=PULL, at=101.):
    d.fire(book, key=d.key)
    d.step()
    return d.fill(book, at)


def net_pct(d, px):
    """what a sale of the whole position at px returns on the money paid, after both charges."""
    p = d.cb.pos
    from apex.engine.summit_entry import fees
    cost = p["fill_entry"] * p["qty"]
    return 100. * ((px * p["qty"] - cost) - p["buy_fee"] - fees(p["qty"], px * p["qty"], False, d.day)) / cost


# ── which days, which trade ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("day,expiry,trades", [
    (EVE, EXPIRY, True), (EXPIRY, EXPIRY, True), (OTHER, EXPIRY, False),
    ("2027-01-22", "2027-01-25", True),          # Friday: Republic Day moves that expiry to Monday, so Friday is its eve
    ("2027-01-21", "2027-01-25", False),
    ("2027-01-18", "2027-01-19", True)])
@pytest.mark.parametrize("name", BOTH)
def test_trades_only_on_expiry_day_and_the_session_before(tmp_path, name, day, expiry, trades):
    d = desk(tmp_path, name, day, expiry)
    got = take(d)
    assert bool(d.cb.pos) is trades, got
    if trades:
        assert d.cb.pos["exit_plan"] == "hold" and d.cb.pos["true_fill"]
    else:
        assert "expiry" in d.rows("rule_block")[0]["why"]


@pytest.mark.parametrize("name", BOTH)
def test_no_books_before_its_first_day(tmp_path, name):
    d = desk(tmp_path, name, BEFORE, BEFORE)
    assert d.c.members == [] and take(d) is None and d.cb.pos is None


def test_one_trade_a_day_and_only_the_first_of_the_pair(tmp_path):
    d = desk(tmp_path)
    take(d)
    d.quote(160., 125.)
    assert d.step()[0] == "exit"
    d.books[PULL].pos = None
    d.ctx["now_s"] = 200.
    d.fire(ORB, key=d.key)
    assert d.step() is None and not d.cb.ctl.get("owner")
    assert "one trade" in d.rows("rule_block")[-1]["why"]


def test_a_later_signal_is_not_the_first_when_the_account_missed_the_first(tmp_path):
    d = desk(tmp_path)
    d.books[PULL].trades.append(dict(d.pos0, t_in=50., t_out=60., pnl_rs=1.))
    d.fire(ORB, key=d.key)
    assert d.step() is None and "first" in d.rows("rule_block")[0]["why"]


def test_same_step_tie_goes_to_pullback(tmp_path):
    d = desk(tmp_path)
    d.fire(ORB, key=d.key)
    d.fire(PULL, key=d.key)
    d.step()
    assert d.cb.ctl["owner"]["book"] == PULL


def test_a_signal_that_never_filled_does_not_use_up_the_day(tmp_path):
    d = desk(tmp_path)
    d.fire(PULL, key=d.key)
    d.step()
    d.books[PULL].ctl.pop("pending_entry")
    d.ctx["now_s"] = 130.
    d.step()
    assert not d.cb.ctl.get("owner") and d.cb.pos is None
    assert take(d, ORB, at=131.)[0] == "entry" and d.cb.pos["src"] == ORB


# ── the exit ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", BOTH)
@pytest.mark.parametrize("book", [PULL, ORB])
def test_the_source_books_exit_is_ignored(tmp_path, name, book):
    d = desk(tmp_path, name)
    take(d, book)
    d.quote(160., 90., book=book)
    d.source_exit(book, 90.)
    assert d.books[book].pos is None
    assert d.step() is None and d.cb.pos and d.cb.pos["last"] == 90.
    d.quote(400., 125., book=book)
    kind, t = d.step()
    assert kind == "exit" and t["reason"].startswith("TARGET") and t["net_rs"] > 0


@pytest.mark.parametrize("name", BOTH)
def test_target_is_ten_per_cent_after_both_charges_on_the_price_paid(tmp_path, name):
    d = desk(tmp_path, name)
    take(d)
    px = next(p / 20 for p in range(2000, 2600) if net_pct(d, p / 20) >= 10.)
    d.quote(160., px - .05)
    assert d.step() is None and d.cb.pos
    d.quote(161., px)
    kind, t = d.step()
    assert kind == "exit" and t["fill_out"] == truefill.SWEEP and t["fill_exit"] == px
    assert t["net_rs"] / (t["fill_entry"] * t["qty"]) >= .0999
    row = d.rows("exit")[-1]
    assert row["plan"] == "hold" and row["net_rs"] == t["net_rs"]


def test_the_whole_position_must_fetch_the_target_not_the_best_bid(tmp_path):
    d = desk(tmp_path)
    take(d)
    d.quote(160., 125.)
    d.ctx["entry_snap"].update(bpx=[[125., 60.]], bq=[[65, 5000]], bqty=[65])
    assert d.step() is None and d.cb.pos


@pytest.mark.parametrize("name,sold", [("conductor_ee", False), ("conductor_e50", True)])
def test_only_the_second_account_has_the_stop(tmp_path, name, sold):
    d = desk(tmp_path, name)
    take(d)
    paid = d.cb.pos["fill_entry"]
    d.quote(160., round(paid * .5, 1) + .5)
    assert d.step() is None and d.cb.pos
    d.quote(161., round(paid * .5, 1) - .5)
    got = d.step()
    assert bool(got) is sold and (d.cb.pos is None) is sold
    if sold:
        assert got[1]["reason"].startswith("STOP") and got[1]["net_rs"] < 0


def test_a_junk_bid_or_a_stale_quote_is_not_a_stop(tmp_path):
    d = desk(tmp_path, "conductor_e50")
    take(d)
    d.quote(160., 5., last=95.)                             # a resting junk order while the option trades at 95
    assert d.step() is None and d.cb.pos
    d.quote(161., 40.)
    d.q["age"] = 60.
    assert d.step() is None and d.cb.pos
    d.quote(162., 40.)
    d.ctx["blackout"] = {"on": True}
    assert d.step() is None and d.cb.pos


@pytest.mark.parametrize("day", [EVE, EXPIRY])
@pytest.mark.parametrize("name", BOTH)
def test_out_by_1525_on_both_days_even_without_a_quote(tmp_path, name, day):
    d = desk(tmp_path, name, day)
    take(d)
    d.source_exit(PULL, 97.)
    d.quote(300., 88.)
    y, m, dd = map(int, day.split("-"))
    d.ctx["now_dt"] = datetime(y, m, dd, 15, 24, 59)
    assert d.step() is None and d.cb.pos
    d.ctx["now_dt"] = datetime(y, m, dd, 15, 25)
    d.ctx["by_key"] = {}
    kind, t = d.step()
    assert kind == "exit" and t["reason"].startswith("TIME") and t["exit"] == 88. and t["stale_exit"]


def test_a_missing_index_price_never_sells_it_early(tmp_path):
    """the base account sells an Opening range trade when Nifty and the future are both silent; this one needs neither."""
    d = desk(tmp_path)
    take(d, ORB)
    d.ctx["risk_only"] = True
    for now in (160., 200., 260.):
        d.quote(now, 95., book=ORB)
        assert d.step() is None and d.cb.pos
    d.quote(300., 125., book=ORB)
    assert d.step()[0] == "exit"


def test_a_restart_in_mid_trade_keeps_the_trade_and_the_one_a_day(tmp_path):
    d = desk(tmp_path)
    take(d)
    d.source_exit(PULL, 97.)
    again = paper.Book.from_json(d.cb.to_json()) if hasattr(paper.Book, "from_json") else d.cb
    d.cb = again
    d.c = conductor.comparison_conductor(EVE, list(config.VARIANTS), "conductor_ee", config.VARIANTS["conductor_ee"])
    d.c.log_dir = str(tmp_path)
    d.quote(400., 125.)
    assert d.step()[0] == "exit" and len(d.cb.trades) == 1
    d.ctx["now_s"] = 500.
    d.fire(ORB, key=d.key)
    assert d.step() is None and not d.cb.ctl.get("owner")


# ── registration; what must not move ────────────────────────────────────────────────────────────────────────────────
def test_registration_is_dated_and_leaves_the_pair_and_the_round_alone():
    assert config.EVE_SHADOWS == BOTH and config.EVE_FROM == "2026-12-31" and not config.validate()
    for name, policy in zip(BOTH, ("ee", "e50")):
        p = config.VARIANTS[name]
        assert p["conductor"] and p["shadow_policy"] == policy and p["twin"]
        assert name in learning.SHADOW_ACCOUNTS
    assert config.panel_books(BEFORE) == config.PAIR_PANEL and config.panel_books(OTHER) == config.PAIR_PANEL + BOTH + config.CLIMB_SHADOWS
    assert set(config.live_books(OTHER)) - set(config.live_books(BEFORE)) == set(BOTH + config.CLIMB_SHADOWS)
    assert set(config.live_books(OTHER)) == set(summit_readiness.account_sources(OTHER))
    assert set(config.live_books(BEFORE)) == set(summit_readiness.account_sources(BEFORE))
    assert conductor.live_conductor(OTHER, list(config.VARIANTS), log_dir="").policy == "pair"
    assert not set(BOTH) & set(rounds.ROUNDS[0]["challengers"])
    assert all(config.PAIR_LABELS[n] != n for n in BOTH)


def test_the_live_pair_still_leaves_with_its_source_on_an_eve(tmp_path):
    d = desk(tmp_path, "conductor")
    take(d)
    d.quote(160., 125.)
    assert d.step() is None and d.cb.pos["exit_plan"] == "source"
    d.source_exit(PULL, 125.)
    assert d.step()[1]["reason"] == "TEST source exit"


@pytest.mark.parametrize("day,shown", [(BEFORE, False), (OTHER, True), (EVE, True)])
def test_the_nightly_scorecard_lists_them_from_their_first_day(tmp_path, day, shown):
    from apex.conductor import scorecard
    names = [r["account"] for r in scorecard.build(day, str(tmp_path))["today"]]
    assert scorecard.SINCE == {n: config.EVE_FROM for n in BOTH + config.CLIMB_SHADOWS}
    assert (set(BOTH) <= set(names)) is shown and names[0] == "conductor"


def test_the_offline_twin_uses_the_same_entry_rule():
    trig = datetime(2027, 1, 4, 10, tzinfo=config.IST).timestamp()
    t = {"key": f"NIFTY|OPT|{EXPIRY}|25000|CE"}
    for policy in ("ee", "e50"):
        admit = conductor.offline_admit(policy)
        assert admit(trig, {"book": PULL}, t, [], {}) is None
        assert "one trade" in admit(trig, {"book": PULL}, t, [t], {})
        assert "expiry" in admit(trig - 4 * 86400, {"book": PULL}, t, [], {})
