"""23 Dec evening (docs/187, research/live23dec): the PAIR account and its shadows, as classes on constructed quotes.

From config.PAIR_FROM the live account ("conductor") follows Pullback (apex_edge) first and Opening range
(spot_orb45) second, refuses nothing and leaves when the source book's own trade leaves. Shadows: conductor_pf (the
early profit floor), conductor_p4 (two more books, each resting after its second loss), conductor_pp (Opening range
on the premium plan; its exits are tested on the whole engine in tests/test_pair_engine_24dec.py). A day before
PAIR_FROM is unchanged. The live launcher's shape (readiness, conductor_y23, the panel) is tested in that file too.
"""
import json
import os

import pytest

from apex import config
from apex.conductor import account_sim
from apex.engine import conductor, paper, summit, summit_readiness
from tests import test_truefill_23dec as tf

DAY, BEFORE = "2026-12-24", "2026-12-23"
KEY, LOT = tf.KEY, config.LOT_SIZE
PULL, ORB, LEAD, BRK = "apex_edge", "spot_orb45", "ts_c20_9y", "noise_brk"


class Desk:
    """One account, its source books and a constructed market (tests/test_truefill_23dec._market)."""

    def __init__(self, tmp_path, name="conductor", day=DAY):
        order = list(config.VARIANTS)
        self.day, self.name = day, name
        if name == "conductor":
            self.c = conductor.live_conductor(day, order, log_dir=str(tmp_path))
        else:
            self.c = conductor.comparison_conductor(day, order, name, config.VARIANTS[name])
            self.c.log_dir = str(tmp_path)
        self.books = {n: paper.Book(n, config.VARIANTS[n], day) for n in (PULL, ORB, LEAD, BRK)}
        self.cb = paper.Book(name, config.VARIANTS[name], day)
        self.ctx, self.q, self.pos0 = tf._market(day)
        self.ctx["now_s"] = 100.
        self.log = os.path.join(str(tmp_path), f"{name}_{day}.jsonl")

    def step(self):
        return self.c.step(self.cb, self.books, self.ctx)

    def fire(self, book, **more):
        self.books[book].ctl["pending_entry"] = dict(dict(t=self.ctx["now_s"], time="10:00:00", key=KEY,
                                                          why="TEST signal", weather_trig={}), **more)

    def fill(self, book, at=101.):
        """the source book's own fill, on a later print, as paper.try_fill_entry leaves it."""
        b = self.books[book]
        pe = b.ctl.pop("pending_entry")
        self.ctx["now_s"] = at
        b.pos = dict(self.pos0, trigger_t=pe["t"], t_in=at, why=pe["why"])
        return self.step()

    def take(self, book):
        self.fire(book)
        assert self.step() == ("owner", self.cb.ctl["owner"])
        got = self.fill(book)
        assert got and got[0] == "entry", (got, self.c.reason, self.cb.blocked)
        return self.cb.pos

    def quote(self, now, bid, last=None, best=None, book=PULL):
        """a later moment: the held option's bid ladder, last price and the source book's running best."""
        self.ctx["now_s"] = now
        stamp = int((now - .1) * 1e9)
        self.q.update(bid=bid, ask=bid + 1., ltp=last if last is not None else bid, age=.1)
        self.ctx["entry_snap"].update(depth_ns=[stamp], recv_ns=[stamp], bqty=[5000], aqty=[5000],
                                      bpx=[[bid, bid - .5]], bq=[[5000, 5000]], apx=[[bid + 1., bid + 1.5]],
                                      aq=[[5000, 5000]])
        if best is not None:
            self.books[book].pos["best_prem"] = best

    def source_exit(self, book, px, now=None):
        if now is not None:
            self.ctx["now_s"] = now
        return paper.close_trade(self.books[book], self.ctx, px, "TEST source exit", self.q)

    def rows(self, event=None):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as fh:
            rows = [json.loads(x) for x in fh if x.strip()]
        return [r for r in rows if event is None or r["event"] == event]


# ── before PAIR_FROM: nothing changes ────────────────────────────────────────────────────────────────────────────────
def test_the_day_is_a_dated_switch():
    assert config.PAIR_FROM == (os.environ.get("APEX_PAIR_FROM") or "2026-12-24")
    assert config.pair_on(DAY) and config.pair_on("2027-01-04") and not config.pair_on(BEFORE)
    assert not config.pair_on(None) and not config.pair_on("")           # a day not known yet is never a pair day
    assert config.live_books(BEFORE) == config.SUMMIT_LIVE_BOOKS == config.panel_books(BEFORE)
    assert config.SUMMIT_LIVE_BOOKS == ("conductor", "trial_summit", "trial_plan_pressure", "trial_entry")


def test_before_the_day_the_live_account_and_its_books_are_as_they_were(tmp_path):
    order = list(config.VARIANTS)
    old = conductor.live_conductor(BEFORE, order, log_dir=str(tmp_path))
    assert type(old) is conductor.AdaptiveConductor and old.policy == "summit"       # (ManagedSummit under the launcher)
    five = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45")
    assert tuple(m["book"] for m in old.members) == five == conductor.account_books(BEFORE) == conductor.summit_books(DAY)
    assert conductor.account_books("2026-12-10") == five[:4]
    for name in ("conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl"):                    # the new shadows never trade then
        c = conductor.comparison_conductor(BEFORE, order, name, config.VARIANTS[name])
        assert type(c) is conductor.PairConductor and c.members == [] and c.reason == "pool empty"
    for policy in conductor.PAIR_POLICIES:
        assert conductor.shadow_members(policy, old.members, old.order, BEFORE, "x") == []


def test_before_the_day_the_old_account_still_refuses_and_writes_the_old_journal(tmp_path, monkeypatch):
    d = Desk(tmp_path, day=BEFORE)
    assert d.c.policy == "summit"
    d.fire(PULL, signal_trig={"z": -2.0})
    assert d.step() is None and "falling knife" in d.rows("rule_block")[0]["why"]
    assert conductor.exit_fill(BEFORE, {"true_fill": True, "fill_entry": 1.}) == {}
    assert not any(r["event"] == "path" for r in d.rows())


# ── from PAIR_FROM: the live account ─────────────────────────────────────────────────────────────────────────────────
def test_from_the_day_the_live_account_is_the_pair_in_its_order(tmp_path):
    d = Desk(tmp_path)
    c = d.c
    assert type(c) is conductor.PairConductor and c.name == "conductor" and c.policy == "pair"
    assert [m["book"] for m in c.members] == [PULL, ORB] == list(config.PAIR_BOOKS)   # not pool.json's return order
    assert all(m["rule"] is None and conductor.tier_of(m) == 1 and m["standing"] == "full" for m in c.members)
    assert c.guards == [] and c.regime_mode is False and not hasattr(c, "features")
    assert conductor.account_books(DAY) == (PULL, ORB)
    line = c.describe()[0]
    assert line == ("PAIR: Pullback (apex_edge) first, Opening range (spot_orb45) second; no refusals; "
                    "each trade leaves with its source book (docs/187, research/live23dec)")
    with pytest.raises(ValueError):                    # the plain shadow class would apply its own rules to the policy
        conductor.AdaptiveConductor(DAY, list(config.VARIANTS), "pair", "conductor")


@pytest.mark.parametrize("why", ["knife", "delta", "summit rule"])
def test_a_signal_the_old_account_refused_is_taken(tmp_path, monkeypatch, why):
    more = {"knife": dict(signal_trig={"z": -2.0}), "delta": dict(weather_trig={"delta": 0.40}), "summit rule": {}}[why]
    if why == "summit rule":
        monkeypatch.setattr(summit, "refuse", lambda *a, **k: "summit: TEST rule")
    pe = dict(dict(t=100., time="10:00:00", key=KEY, why="TEST signal", weather_trig={}), **more)
    old = conductor.AdaptiveConductor(DAY, list(config.VARIANTS), "summit", "trial_summit", log_dir="")
    d = Desk(tmp_path)
    said = old._check({"book": PULL, "rule": None}, pe, paper.Book("trial_summit", {}, DAY), d.books, d.ctx, None)
    assert said and {"knife": "falling knife", "delta": "|delta| 0.4 is under", "summit rule": "summit"}[why] in said
    if why == "summit rule":
        monkeypatch.setattr(summit, "refuse", lambda *a, **k: pytest.fail("the pair asks no summit rule"))
    d.books[PULL].ctl["pending_entry"] = dict(pe)
    assert d.step()[0] == "owner" and d.cb.ctl["owner"]["book"] == PULL
    assert d.fill(PULL)[0] == "entry" and d.cb.pos["src"] == PULL
    assert not d.rows("rule_block") and d.c.refused == []


def test_other_books_signals_are_not_the_accounts(tmp_path):
    d = Desk(tmp_path)
    for book in (LEAD, BRK):
        d.fire(book)
    assert d.step() is None and "owner" not in d.cb.ctl and d.c.reason == "flat: no eligible trigger"
    assert not d.rows("owner") and not d.rows("rule_block")


def test_same_step_pullback_wins_over_opening_range(tmp_path):
    d = Desk(tmp_path)
    d.fire(ORB)
    d.fire(PULL)
    assert d.step()[0] == "owner" and d.cb.ctl["owner"]["book"] == PULL
    lost = d.rows("lost_priority")
    assert len(lost) == 1 and lost[0]["book"] == ORB and lost[0]["to"] == PULL
    d2 = Desk(tmp_path / "b")                                               # alone, Opening range is taken
    os.makedirs(tmp_path / "b")
    assert d2.take(ORB)["src"] == ORB


def test_mechanics_stay_one_position_blackout_and_affordability(tmp_path):
    d = Desk(tmp_path)
    d.ctx["blackout"] = {"on": True}
    d.fire(PULL)
    assert d.step() is None and d.c.reason == "flat: data blackout"
    d.ctx.pop("blackout")
    d.books[PULL].ctl.clear()
    held = d.take(PULL)
    d.ctx["now_s"] = 150.
    d.fire(ORB)                                                             # a second signal while holding
    assert d.step() is None and d.cb.pos is held
    assert d.rows("occupied")[0]["book"] == ORB and d.c.refused[-1]["book"] == ORB
    poor = Desk(tmp_path / "poor")
    os.makedirs(tmp_path / "poor")
    poor.cb.capital = 100. * LOT                                            # the price fits, the charges do not
    poor.fire(PULL)
    poor.step()
    assert poor.fill(PULL) is None and poor.cb.pos is None and poor.rows("unaffordable")


def test_the_account_leaves_when_its_source_leaves_and_the_journal_has_the_whole_fill(tmp_path):
    d = Desk(tmp_path)
    held = d.take(PULL)
    assert held["true_fill"] and held["exit_plan"] == "source" and held["source_instance"] == PULL
    assert held["entry"] == 97. and held["fill_entry"] > 100.               # the rule price and the account's own
    assert d.rows("management")[0]["plan"] == "source"
    d.quote(160., bid=120., last=121.)
    assert d.step() is None and d.cb.pos is held                            # the source holds: so does the account
    src = d.source_exit(PULL, 121.)
    kind, t = d.step()
    assert kind == "exit" and d.cb.pos is None and t["reason"] == "TEST source exit" == src["reason"]
    assert t["exit"] == 121. and t["fill_exit"] == 120. and t["fill_out"] == "sweep"
    row = d.rows("exit")[0]
    assert row["book"] == PULL and "rule" in row and row["capital"] == d.cb.capital
    assert row["best_prem"] == round(t["best_prem"], 2) > 0                 # the best price of the hold, on the exit row
    assert conductor.exit_fill(DAY, {}) == {"best_prem": None}
    for k in conductor.EXIT_FILL_KEYS:
        assert row[k] == t[k], k
    assert row["net_rs"] == pytest.approx((120. - held["fill_entry"]) * held["qty"] - row["fees_rs"], abs=.02)
    assert d.cb.capital == pytest.approx(config.START_CAPITAL + t["net_rs"])


def test_no_account_exit_of_its_own_and_no_clock(tmp_path, monkeypatch):
    """a trade entered after 14:00 and well in profit: the old account's late take sold it; the pair holds."""
    d = Desk(tmp_path)
    held = d.take(PULL)
    monkeypatch.setattr(summit, "take_now", lambda *a, **k: True)
    d.quote(1000., bid=130.)
    assert d.c._own_exit(d.cb, d.books, d.ctx, PULL) is None and d.step() is None and d.cb.pos is held


# ── the journal: one "path" line a minute ────────────────────────────────────────────────────────────────────────────
def test_the_held_trade_writes_one_path_line_a_minute(tmp_path):
    d = Desk(tmp_path)
    held = d.take(PULL)
    for now in (101.1, 110., 150., 161.1):                                   # 101.1 is the first holding step
        d.quote(now, bid=105., last=106., best=107.)
        d.step()
    rows = d.rows("path")
    assert [r["t"] for r in rows] == [101.1, 161.1]                         # at once, then a minute later: not each step
    r = rows[-1]
    assert (r["book"], r["key"], r["bid"], r["bid_basis"], r["last"], r["best_prem"]) == (PULL, KEY, 105., "sweep", 106., 107.)
    assert r["ret_pct"] == round(100. * (106. / 97. - 1.), 2) and r["held_s"] == 60.1
    assert r["acct_pct"] == round(100. * (105. / held["fill_entry"] - 1.), 2)
    assert all(x.get("event") != "path" for x in d.c.recent)                # never among the voice's last events
    d.ctx["entry_snap"]["depth_ns"] = [0]                                   # no order-book frame: the best bid, said so
    d.ctx["now_s"] = 230.
    d.q.update(age=.1)
    d.step()
    assert d.rows("path")[-1]["bid_basis"] == "top" and d.rows("path")[-1]["bid"] == 105.


# ── conductor_pf: the early profit floor ─────────────────────────────────────────────────────────────────────────────
def test_floor_arms_and_sells_and_never_below_the_arm(tmp_path):
    d = Desk(tmp_path, "conductor_pf")
    assert d.c.policy == "pf" and [m["book"] for m in d.c.members] == [PULL, ORB]
    held = d.take(PULL)
    entry = held["entry"]                                                   # 97: +10 % = 106.7, +3 % = 99.91
    d.quote(160., bid=98., best=106.)                                       # never reached +10 %: no floor, even under +3 %
    assert d.step() is None and d.cb.pos is held
    d.quote(170., bid=104., best=107.)                                      # armed, bid still over the floor
    assert d.step()[0] == "armed" and d.cb.pos is held                      # reported once: the books are saved at once
    assert d.step() is None and d.cb.pos is held
    d.quote(180., bid=100.5, best=107.)                                     # the best bid is over +3 %, the whole size is not
    d.ctx["entry_snap"].update(bq=[[65, 5000]], bqty=[65], bpx=[[100.5, 99.]])
    kind, t = d.step()
    assert kind == "exit" and d.cb.pos is None
    assert t["reason"] == "FLOOR (+3 % after +10 %)" and t["pair_floor"] and t["exit"] <= entry * 1.03 < 100.5
    assert t["fill_out"] == "sweep" and t["fill_exit"] == t["exit"]
    assert d.books[PULL].pos is not None                                    # the source keeps its own trade
    row = d.rows("exit")[0]
    assert row["reason"] == t["reason"] and row["best_prem"] == 107. and row["net_rs"] == t["net_rs"]
    assert all(row[k] == t[k] for k in conductor.EXIT_FILL_KEYS)


def test_floor_reads_its_numbers_at_use_and_waits_for_a_price_it_can_sell_at(tmp_path, monkeypatch):
    d = Desk(tmp_path, "conductor_pf")
    held = d.take(PULL)
    d.quote(160., bid=98., best=103.)
    assert d.step() is None
    d.ctx["blackout"] = {"on": True}
    monkeypatch.setattr(config, "PAIR_FLOOR_ARM_PCT", 5.0)                  # 97 x 1.05 = 101.85 <= 103: armed now
    monkeypatch.setattr(config, "PAIR_FLOOR_PCT", 2.0)
    assert d.step()[0] == "armed" and d.cb.pos is held                            # never in a blackout
    d.ctx.pop("blackout")
    d.q["age"] = 30.
    assert d.step() is None                                                 # nor on a stale quote
    d.quote(161., bid=98., best=103.)
    d.ctx["entry_snap"]["depth_ns"] = [0]
    assert d.step() is None                                                 # nor without an order-book frame for the size
    d.quote(162., bid=98., best=103.)
    d.cb.pos["pending"] = {"reason": "x"}
    d.books[PULL].pos["pending"] = {"reason": "x"}
    assert d.step() is None                                                 # nor while the source's own exit is in flight
    d.books[PULL].pos.pop("pending")
    assert d.step()[1]["reason"] == "FLOOR (+2 % after +5 %)"


def test_the_live_pair_has_no_floor(tmp_path):
    d = Desk(tmp_path)
    held = d.take(PULL)
    d.quote(180., bid=98., best=120.)
    assert d.step() is None and d.cb.pos is held


# ── conductor_p4: two more books, each resting after its own second loss ─────────────────────────────────────────────
def test_p4_takes_four_books_and_rests_a_book_after_its_second_loss_not_its_first(tmp_path):
    d = Desk(tmp_path, "conductor_p4")
    assert [m["book"] for m in d.c.members] == [PULL, ORB, LEAD, BRK] == list(config.PAIR_P4_BOOKS)
    loss = dict(src=LEAD, pnl_rs=-500., t_out=50., key=KEY)
    d.cb.trades.append(dict(loss))
    d.cb.trades.append(dict(loss, pnl_rs=900.))                             # a win is not a loss
    d.cb.trades.append(dict(loss, adjustment="recovery"))                   # nor is a recovery adjustment
    d.fire(LEAD)
    assert d.step()[0] == "owner" and d.cb.ctl["owner"]["book"] == LEAD     # one loss: still taken
    d.cb.ctl.clear()
    d.books[LEAD].ctl.clear()
    d.cb.trades.append(dict(loss))                                          # its second loss
    d.ctx["now_s"] = 120.
    d.fire(LEAD)
    d.fire(BRK)
    assert d.step()[0] == "owner" and d.cb.ctl["owner"]["book"] == BRK      # the Leader rests; the Breakout does not
    block = d.rows("rule_block")
    assert len(block) == 1 and block[0]["book"] == LEAD and block[0]["why"].startswith("rest: Leader has lost 2")
    assert conductor.pair_rest(PULL, d.cb.trades) is None and conductor.pair_rest(LEAD, d.cb.trades)
    assert conductor.offline_admit("p4")(0., {"book": LEAD}, {}, d.cb.trades, {}) == block[0]["why"]
    assert conductor.offline_admit("pair")(0., {"book": LEAD}, {}, d.cb.trades, {}) is None


def test_p4_same_step_order_is_the_pair_first(tmp_path):
    d = Desk(tmp_path, "conductor_p4")
    for b in (BRK, LEAD, ORB):
        d.fire(b)
    assert d.step()[0] == "owner" and d.cb.ctl["owner"]["book"] == ORB
    assert [r["book"] for r in d.rows("lost_priority")] == [LEAD, BRK]


# ── conductor_pp: which trades go on the premium plan (the exits themselves: the whole-engine file) ──────────────────
def test_pp_puts_only_opening_range_trades_on_the_premium_plan(tmp_path):
    d = Desk(tmp_path, "conductor_pp")
    assert d.take(ORB)["exit_plan"] == "premium" and d.rows("management")[0]["plan"] == "premium"
    os.makedirs(tmp_path / "b")
    d2 = Desk(tmp_path / "b", "conductor_pp")
    assert d2.take(PULL)["exit_plan"] == "source"
    os.makedirs(tmp_path / "c")
    live = Desk(tmp_path / "c")
    assert live.take(ORB)["exit_plan"] == "source"                          # the live pair leaves it to the book
    assert config.VARIANTS[conductor.PAIR_PLAN_BOOK]["prem_tgt"] == 20.0
    assert config.VARIANTS[conductor.PAIR_PLAN_BOOK]["prem_stop"] == 10.0
    assert config.VARIANTS[conductor.PAIR_PLAN_BOOK]["max_hold_s"] == 1800


# ── conductor_pl: no Opening-range trade once Nifty has already moved (24 Dec, docs/189) ──────────────────────────────
class _Index:
    def __init__(self, op):
        self.snap = {"open": [op]}


def _moved(d, op, sp):
    d.ctx.update(_eng={"spot_id": 0}, _m=_Index(op), spot=sp)


def test_pl_leaves_only_a_late_opening_range_signal(tmp_path):
    d = Desk(tmp_path, "conductor_pl")
    assert [m["book"] for m in d.c.members] == [PULL, ORB]
    assert any("no spot_orb45 trade once Nifty is 0.5 %" in x for x in d.c.describe())
    _moved(d, 25000., 25125.)                                               # exactly 0.5 % up, a call (KEY is a CE)
    d.fire(ORB)
    assert d.step() is None and not d.cb.ctl.get("owner")
    assert d.rows("rule_block")[0]["why"] == "late: Nifty is already 0.50 % from its open in this direction (limit 0.5 %)"
    d.ctx["now_s"] = 120.
    d.fire(ORB)
    d.fire(PULL)                                                            # both at one moment: the other book is taken
    assert d.step()[0] == "owner" and d.cb.ctl["owner"]["book"] == PULL


@pytest.mark.parametrize("op, sp, move", [(25000., 25120., .48), (25000., 24700., -1.2)])
def test_pl_takes_an_early_break_and_one_against_the_days_move(tmp_path, op, sp, move):
    d = Desk(tmp_path, "conductor_pl")
    _moved(d, op, sp)
    pos = d.take(ORB)
    assert pos["index_move_pct"] == move and d.rows("management")[0]["index_move_pct"] == move
    assert pos["exit_plan"] == "source"


def test_pl_without_a_reading_takes_the_trade_and_the_live_pair_has_no_such_rule(tmp_path):
    for i, spoil in enumerate((dict(op=0., sp=25500.), dict(op=float("nan"), sp=25500.), dict(op=25000., sp=None), None)):
        os.makedirs(tmp_path / str(i))
        d = Desk(tmp_path / str(i), "conductor_pl")
        if spoil:
            _moved(d, spoil["op"], spoil["sp"])
            if spoil["sp"] is None:
                assert conductor.index_move(d.ctx) is None
                continue
        assert d.take(ORB)["index_move_pct"] is None
    os.makedirs(tmp_path / "live")
    live = Desk(tmp_path / "live")
    _moved(live, 25000., 25500.)
    assert "index_move_pct" not in live.take(ORB)
    key = KEY.replace("|CE", "|PE")
    assert conductor.pair_late(ORB, key, -.5) and conductor.pair_late(ORB, key, .9) is None
    assert conductor.pair_late(PULL, key, -.9) is None and conductor.pair_late(ORB, key, None) is None


# ── registration, the nightly list, the offline twin ─────────────────────────────────────────────────────────────────
def test_registration_nightly_list_and_labels():
    from apex.engine import learning
    for name, policy in (("conductor_pf", "pf"), ("conductor_p4", "p4"), ("conductor_pp", "pp"), ("conductor_pl", "pl")):
        p = config.VARIANTS[name]
        assert p["conductor"] and p["shadow_policy"] == policy and p["twin"]
    assert not config.validate()
    assert set(config.PAIR_SHADOWS) <= set(learning.SHADOW_ACCOUNTS)
    assert config.PAIR_PANEL == ("conductor", "conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")
    assert [config.PAIR_LABELS[n] for n in config.PAIR_PANEL] == [
        "Live account: Pullback, then Opening range", "Account: live rules as on 23 December",
        "Live pair with a +3 % profit floor", "Live pair plus the Leader and the Breakout",
        "Live pair, Opening range on Pullback's exits", "Live pair, no late Opening range buys"]   # apex/book_names.py
    assert config.panel_books(DAY) == config.PAIR_PANEL
    assert config.live_books(DAY) == config.SUMMIT_LIVE_BOOKS + config.PAIR_SHADOWS
    assert not conductor.pool_problems(conductor.load_pool())               # the pool file is untouched and still sound


def test_offline_twin_gives_the_pair_no_delta_line_and_pullback_first():
    from datetime import datetime
    trig = datetime.fromisoformat(f"{DAY}T10:00:00").replace(tzinfo=config.IST).timestamp()
    def trade(dt, ret):
        return dict(key=KEY, strike=25000, rr="CE", trigger_t=trig + dt, t_in=trig + dt + 1, t_out=trig + dt + 600,
                    entry=100., exit=100. + ret, ret_pct=ret, weather_trig={"delta": 0.40})
    books = {PULL: {"trades": [trade(0, 5.)]}, ORB: {"trades": [trade(0, -5.), trade(900, 7.)]},
             LEAD: {"trades": [trade(2000, 9.)]}}
    pair = account_sim.simulate({DAY: books}, conductor.load_pool(), policy="pair")[DAY]
    assert [t["src"] for t in pair["trades"]] == [PULL, ORB] and pair["counts"]["rule_block"] == 0
    assert account_sim.simulate({DAY: books}, conductor.load_pool(), policy="p4")[DAY]["n"] == 3
    assert account_sim.simulate({BEFORE: books}, conductor.load_pool(), policy="pair")[BEFORE]["n"] == 0


# ── readiness: the checks themselves (the launcher's configuration is exercised in the whole-engine file) ────────────
def test_account_sources_by_day():
    assert summit_readiness.account_sources(BEFORE) == {n: None for n in summit_readiness.FEATURES}
    got = summit_readiness.account_sources(DAY)
    assert list(got) == list(summit_readiness.PAIR_ACCOUNTS) and got["conductor"] == (PULL, ORB)
    assert got["conductor_p4"] == (PULL, ORB, LEAD, BRK) and got["conductor_y23"] == conductor.summit_books(DAY)
    assert got["trial_entry"] == conductor.summit_books(DAY)


# ── the journal gap: every writer of an "exit" row carries the account's own fill (from PAIR_FROM only) ──────────────
def _held(c, name, tmp_path, day, src=PULL, tier=1):
    ctx, q, pos = tf._market(day)
    cb = paper.Book(name, {}, day)
    held = c._open(cb, pos, ctx, dict(book=src, t=100., key=KEY, tier=tier, rule="R-TEST"))
    assert held["true_fill"]
    ctx["now_s"] = 400.
    stamp = int(399.9e9)
    q.update(bid=110., ask=111., ltp=110.5, age=.1)
    ctx["entry_snap"].update(depth_ns=[stamp], recv_ns=[stamp], bqty=[5000], aqty=[5000], bpx=[[110., 109.5]],
                             bq=[[5000, 5000]], apx=[[111., 111.5]], aq=[[5000, 5000]])
    return cb, ctx, q


def _exit_row(tmp_path, name, day):
    with open(os.path.join(str(tmp_path), f"{name}_{day}.jsonl"), encoding="utf-8") as fh:
        rows = [json.loads(x) for x in fh if '"exit"' in x]
    rows = [r for r in rows if r["event"] == "exit"]
    assert len(rows) == 1
    return rows[0]


@pytest.mark.parametrize("day", [DAY, BEFORE])
@pytest.mark.parametrize("writer", ["late take", "no underlying", "take-over", "plan or pressure"])
def test_every_exit_row_carries_rule_and_fill_from_the_day_only(tmp_path, monkeypatch, writer, day):
    order = list(dict.fromkeys((*config.VARIANTS, "summit_turn")))
    books = {n: paper.Book(n, config.VARIANTS[n], day) for n in (PULL, ORB, LEAD)}
    if writer == "late take":
        name = "trial_summit"
        c = conductor.AdaptiveConductor(day, order, "summit", name, log_dir=str(tmp_path))
        cb, ctx, q = _held(c, name, tmp_path, day)
        monkeypatch.setattr(summit, "take_now", lambda *a, **k: True)
        got = c._own_exit(cb, books, ctx, PULL)
    elif writer == "no underlying":
        name = "trial_summit"
        c = conductor.AdaptiveConductor(day, order, "summit", name, log_dir=str(tmp_path))
        cb, ctx, q = _held(c, name, tmp_path, day)
        got = c._risk_exit(cb, books, ctx, PULL)
    elif writer == "take-over":
        name = "conductor_m"
        c = conductor.Conductor(day, order, name=name, log_dir=str(tmp_path))
        cb, ctx, q = _held(c, name, tmp_path, day, src=ORB, tier=2)
        other = KEY[:-8] + "25050|CE"
        ctx["by_key"][other] = dict(q, key=other)
        pe = dict(t=399., key=other, why="TEST", weather_trig={})
        books[LEAD].pos = dict(key=other, entry=20., trigger_t=399., t_in=400.)
        got, _chosen = c._takeover(cb, books, ctx, [({"book": LEAD, "rule": None, "tier": 1}, pe)], None, ORB)
    else:
        from apex.engine.summit_policy import ManagedSummit
        name = "conductor_y23"
        c = ManagedSummit(day, order, name, "entry_plan_pressure", log_dir=str(tmp_path))
        cb, ctx, q = _held(c, name, tmp_path, day)
        got = c._record(cb, ctx, paper.close_trade(cb, ctx, 110.5, "SUMMIT opposing pressure", q))
    assert got and got[0] == "exit", got
    t, row = got[1], _exit_row(tmp_path, name, day)
    assert t["true_fill"] and t["fill_exit"] == 110. and row["reason"] == t["reason"]
    if day == DAY:
        assert row["rule"] == "R-TEST"
        assert all(row[k] == t[k] for k in conductor.EXIT_FILL_KEYS), row
    else:                                               # an earlier day's journal row is what it was
        assert not set(conductor.EXIT_FILL_KEYS) & set(row)
        assert ("rule" in row) is (writer != "plan or pressure")
