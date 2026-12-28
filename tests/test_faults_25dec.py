"""24 Dec evening, the book-mistakes study.
A  A premium stop, target or lock reads the option only; it must not wait for the Nifty index, nor hide the futures stop.
B  Good index seconds refused while the guard learns the day's spread go back into the opening range once it is learned."""
import datetime as dt
import types
from collections import deque

import pytest

from apex import config
from apex.engine import paper
import apex.engine_main as EM

T0 = dt.datetime(2026, 12, 30, 9, 15, 0, tzinfo=config.IST).timestamp()


@pytest.fixture(autouse=True)
def _fixes_on(monkeypatch):
    monkeypatch.setattr(config, "LIVE_FIXES_FROM", "2026-01-01")


def test_the_live_fixes_wait_for_the_owner(monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("apex.cfg_as_shipped", config.__file__)
    shipped = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shipped)
    monkeypatch.setattr(config, "LIVE_FIXES_FROM", shipped.LIVE_FIXES_FROM)
    if not config.live_fixes("2026-12-30"):
        assert _sold("apex_edge", 88.0, 9e9) is None                    # exactly as before
        acc, step = _account(103.0)
        assert step(T0 + 4000)


# ---- A ----
def _held(name, entry=100.0):
    day = "2026-12-30"
    b = paper.Book(name, config.VARIANTS[name], day)
    b.pos = {"key": "K", "id": 1, "strike": 25000.0, "rr": "CE", "expiry": "2027-01-05", "lots": 1, "qty": 65, "slices": 1,
             "entry": entry, "entry_bid": 99.9, "entry_ask": 100.1, "t_in": T0 + 3600, "time_in": "10:15:00", "dir": 1,
             "fut_in": 25100.0, "best": 25100.0, "trail": False, "fut_in_ltp": 25100.0, "spot_in": 25000.0, "delta_in": .5,
             "iv_in": 12.0, "why": "t", "advisors": {}, "episode": None, "ep_type": None, "peak_pts": 0.0, "best_prem": entry,
             "gap": False, "regime": None, "phase_in": "CTS", "signal": {}, "pb": {"origin": 24900.0, "rng": 80.0, "ext_px": 25080.0},
             "orb": {"d": 1, "stop": 24900.0, "or_hi": 24999.0, "or_lo": 24900.0}}
    return b


def _ctx(now, px, spot_age, fut=25100.0, opt_age=0.1):
    o = {"id": 1, "key": "K", "ltp": px, "bid": px - .1, "ask": px + .1, "age": opt_age, "delta": .5, "rr": "CE", "strike": 25000.0,
         "expiry": "2027-01-05"}
    return {"now_s": now, "now_dt": dt.datetime.fromtimestamp(now, config.IST), "fut": fut, "fut_mid": fut, "spot": 25000.0,
            "spot_age": spot_age, "fut_age": 0.1, "by_key": {"K": o}, "by_id": {1: o}, "blackout": {}, "domino": {"z": 0.0},
            "book_state": {}, "straddle_watch": {}}


def _sold(name, px, spot_age, steps=8, **kw):
    b, t = _held(name), T0 + 3700
    for k in range(steps):
        r = paper.check_exit(b, _ctx(t + .5 * k, px, spot_age, **kw))
        if r:
            return r
    return None


@pytest.mark.parametrize("name", ["apex_edge", "spot_orb45"])
@pytest.mark.parametrize("age", [0.2, 30.0, 9e9])
def test_premium_stop_fires_whatever_the_index_does(name, age):
    r = _sold(name, 88.0, age)
    assert r and "premium" in r["reason"] and r["reason"].startswith("STOP")


def test_premium_target_fires_with_the_index_untrusted():
    r = _sold("apex_edge", 121.0, 9e9)
    assert r and r["reason"].startswith("TARGET")


@pytest.mark.parametrize("name", ["apex_edge", "spot_orb45"])
def test_nothing_is_sold_early_or_on_a_dead_option_quote(name):
    assert _sold(name, 97.0, 9e9) is None                    # no stop reached
    assert _sold(name, 88.0, 9e9, opt_age=30.0) is None      # the option itself is silent: no decision on an old price


# ---- B ----
def _eng():
    o = types.SimpleNamespace(_basis_hist=deque(), _sp_chg=None, _spot_bad="", evs=[], spot_hist=deque(), weather=None, spot_id=0)
    o.ev = lambda k, x: o.evs.append(x)
    o.seen, o.day = [], []
    o._still_learning = types.MethodType(EM.Engine._still_learning, o)
    o._add_spot = types.MethodType(EM.Engine._add_spot, o)
    o.impulse = types.SimpleNamespace(add=lambda t, p: o.seen.append((t, p)))
    o.day_state = types.SimpleNamespace(add=lambda t, p, hm: o.day.append((t, p, hm)))
    return o


def _run(o, secs, spot_of, fut_of, t0=T0):
    for k in range(secs):
        t = t0 + k
        o.now_s, o.now_dt = float(t), dt.datetime.fromtimestamp(t, config.IST)
        EM.Engine._spot_guard(o, float(t), spot_of(k), fut_of(k), None)
        if o._spot_bad:
            EM.Engine._hold_spot(o, float(t), spot_of(k), fut_of(k), 0.2)
        elif not o._still_learning(float(t), float(spot_of(k)), float(fut_of(k))):
            EM.Engine._release_spot(o, float(t))
            EM.Engine._add_spot(o, float(t), float(spot_of(k)))


def test_the_opening_minute_comes_back_once_the_spread_is_known():
    o = _eng()
    spot = lambda k: 25760.0 if k == 7 else 25800.0 + (k % 7)
    _run(o, 200, spot, lambda k: spot(k) + 105.0)
    assert [t for t, _ in o.spot_hist] == [T0 + k for k in range(200)]        # every second, in order, none twice
    assert min(p for _, p in o.spot_hist) == 25760.0                          # the opening low is in the range
    assert len(o.seen) == len(o.day) == 200 and o.day[0][2] == config.hm(dt.datetime.fromtimestamp(T0, config.IST))


def test_no_second_is_lost_when_the_spread_wobbles_round_the_limit():
    o = _eng()                                               # agent 20: at 98 to 102 points trusted and refused seconds mix
    spot = lambda k: 25700.0 + k if k < 30 else 25800.0
    _run(o, 200, spot, lambda k: spot(k) + (98 if k % 6 == 5 else 102))
    assert [t for t, _ in o.spot_hist] == [T0 + k for k in range(200)] and min(p for _, p in o.spot_hist) == 25700.0


def test_a_wild_print_in_the_opening_minute_stays_out():
    o = _eng()
    spot = lambda k: 25300.0 if k == 10 else 25800.0 + (k % 7)
    _run(o, 200, spot, lambda k: 25905.0 + (k % 7))
    assert min(p for _, p in o.spot_hist) >= 25800.0 and len(o.spot_hist) == 199


def test_later_in_the_day_refused_prints_are_never_put_back():
    o = _eng()
    _run(o, 300, lambda k: 25800.0 + (k % 7), lambda k: 25820.0 + (k % 7))
    _run(o, 40, lambda k: 26301.0 + (k % 5), lambda k: 25820.0 + (k % 7), T0 + 300)
    _run(o, 60, lambda k: 25800.0 + (k % 7), lambda k: 25820.0 + (k % 7), T0 + 340)
    assert max(p for _, p in o.spot_hist) < 25900.0


# ---- C: the account does not leave a sound trade because one engine step had no price ----
def _account(px, name="apex_edge"):
    from apex.engine import conductor as C
    acc = types.SimpleNamespace(name="conductor", day="2026-12-30", reason="", sold=[])
    acc._sale_price = lambda ctx, pos: (ctx["px"], {})
    acc._log = lambda *a, **k: acc.sold.append(a[1])
    cb, src = _held(name), paper.Book(name, config.VARIANTS[name], "2026-12-30")
    step = lambda t, p=None: C.Conductor._risk_exit(acc, cb, {name: src}, _ctx(t, px, 9e9) | {"px": px if p is None else p}, name)
    return acc, step


@pytest.mark.parametrize("name", ["apex_edge", "spot_orb45"])
def test_a_moment_without_prices_does_not_sell_the_trade(name):
    acc, step = _account(103.0, name)
    assert all(step(T0 + 4000 + .5 * k) is None for k in range(20)) and not acc.sold


def test_a_long_outage_still_closes_it_and_two_short_ones_do_not_add_up():
    acc, step = _account(103.0)
    assert all(step(T0 + 4000 + .5 * k) is None for k in range(20))       # 10 s, then prices are back
    acc._risk_since = None                                                # Conductor._step does this on a step with prices
    assert all(step(T0 + 4300 + 6.0 * k) is None for k in range(3))       # another 12 s, on a slow engine
    assert step(T0 + 4318)                                                # this one lasts: closed


def test_the_trades_own_stop_works_during_the_wait():
    acc, step = _account(89.0)
    assert step(T0 + 4000) and acc.sold == ["exit"]


# ---- D: the lists of books are ranked by what a trade really earned ----
def _t(entry, ask, exit_, bid, **k):
    return dict({"entry": entry, "entry_ask": ask, "exit": exit_, "exit_bid": bid, "qty": 975, "rr": "CE", "strike": 25000,
                 "ret_pct": 100 * (exit_ / entry - 1), "pnl_pts": exit_ - entry, "time_in": "10:00:00", "time_out": "10:05:00"}, **k)


def _day_books():
    mk = lambda tr: types.SimpleNamespace(day="2026-12-24", pos=None, trades=tr)
    return {"flattered": mk([_t(100.0, 101.0, 101.0, 100.0)] * 5),        # +5.0 on the last price, a loss every time in money
            "honest": mk([_t(100.0, 100.1, 103.0, 102.9)]),
            "no_quote": mk([dict(_t(100.0, None, 101.0, None))])}


def test_after_costs_uses_the_offer_the_bid_and_the_charges():
    from apex.engine.truefill import after_costs
    assert -1.5 < after_costs(_t(100.0, 101.0, 101.0, 100.0), "2026-12-24") < -1.0
    assert after_costs(_t(100.0, None, 101.0, 100.0), "2026-12-24") is None
    acc = _t(100.0, 100.1, 103.0, 102.9, true_fill=True, fill_entry=100.0, net_rs=1950.0)
    assert after_costs(acc, "2026-12-24") == pytest.approx(2.0)


def test_both_lists_put_the_book_that_earned_money_first():
    from apex.engine import indpanel
    from apex.engine.tradecard import leaders
    books = _day_books()
    rows = {r["name"]: r for r in indpanel.shadow_view(books, "conductor", {}, now_s=1.0)["rows"]}
    order = [r["name"] for r in indpanel.shadow_view(books, "conductor", {}, now_s=1.0)["rows"]]
    assert order[0] == "honest" and order[-1] == "flattered"
    assert rows["flattered"]["net"] < 0 < rows["flattered"]["pct"] and rows["flattered"]["net_lost"] == 5
    tot = indpanel.shadow_view(books, "conductor", {}, now_s=1.0)["total"]
    assert (tot["trades"], tot["lost"], tot["won"], tot["up"], tot["down"]) == (7, 5, 2, 2, 1)
    assert rows["no_quote"]["net"] is None and rows["no_quote"]["net_n"] == 0
    assert all(t["a"] < 0 for t in rows["flattered"]["trades"])
    eng = types.SimpleNamespace(books=books, champion="conductor", day="2026-12-24")
    top = leaders.top_books(leaders.from_engine(eng, 1.0), {"side": "CE"})["books"]
    assert top[0]["key"] == "honest" and top[-1]["key"] == "flattered"


# ---- E: test books built as strategies ----
import test_c15_council as C15  # noqa: E402


def _held_council(strat, name="c20_9x"):
    eng, a, b = C15._adapter(buy=10, sell=10 ** 9)
    b = paper.Book(name, config.VARIANTS[name], C15.DAY)
    for s, px in ((10, 150.0), (11, 150.0)):
        c = C15._ctx(s, ltp=px, age=0.2)
        eng._fwd_t = c["now_s"]
        a.step(eng, b, c)
    assert b.pos
    if strat is not None:
        a.strat = strat
    return eng, a, b


class _Trail:
    """a stand-in with the trail's memory (best) and the pause clock (last_exit)"""
    def __init__(self, level):
        self.level, self.best, self.spk, self.last_exit, self.last = level, None, None, -10 ** 9, None

    def on_second(self, i, D, pos):
        if pos is not None:
            self.best = self.level if self.best is None else max(self.best, self.level)
        return None


def test_the_trails_best_point_survives_a_restart():
    eng, a, b = _held_council(_Trail(25100.0))
    step = lambda ad, s, px=150.0: (lambda c: (setattr(eng, "_fwd_t", c["now_s"]), ad.step(eng, b, c)))(C15._ctx(s, ltp=px, age=0.2))
    step(a, 12, 170.0)
    step(a, 13, 160.0)
    assert b.pos["best_prem"] == 170.0                       # the record's best price is kept too
    a2 = C15.council.Adapter("c20_9x", C15.DAY, C15.W0)
    a2.strat = _Trail(25040.0)                               # the price is 60 points lower when the engine comes back
    step(a2, 14)
    assert a2.strat.best == 25100.0
    step(a2, 15)
    assert a2.strat.best == 25100.0


def test_a_sale_the_strategy_did_not_make_still_starts_its_pause():
    eng, a, b = _held_council(None)
    st = a.strat = _Trail(25000.0)
    t_open = a.D.t_open
    b.trades.append({"t_out": t_open + 300.0, "ret_pct": -4.0, "rr": "PE"})
    b.pos = None
    c = C15._ctx(301, age=0.2)
    eng._fwd_t = c["now_s"]
    a.step(eng, b, c)
    assert st.last_exit == 300 and st.last == (-0.04, "PE", 300)
    st.last_exit = 296                                       # its own sale, filled four seconds later: its clock stands
    c = C15._ctx(302, age=0.2)
    eng._fwd_t = c["now_s"]
    a.step(eng, b, c)
    assert st.last_exit == 296


def test_the_plus_five_point_trail_arms_on_an_exact_five():
    from apex.engine.council import c20_9e, c20_9h
    s, e = c20_9e.Strategy(), 60.60
    assert s._floor(e, 65.60 / e - 1, True)[1] == "EXP_TRAIL"
    for mod, g in ((c20_9e, 0.10), (c20_9h, 0.20)):
        s = mod.Strategy()
        s._active_pos, s._earned_floor, s._earned_kind = {}, None, None
        pos = s._active_pos
        fl, kind = s._floor(100.0, g, True)
        assert pos["earned_floor_val"] == fl and pos["earned_floor_kind"] == kind


def test_tomorrows_levels_leave_out_the_closing_auction():
    import json, os
    from apex.engine import daystate
    ds = daystate.DayState("2026-12-24", {})
    for hm, px in ((600, 25700.0), (700, 25600.0), (929, 25650.0), (935, 25900.0), (938, 25500.0)):
        ds.add(float(hm * 60), px, hm)
    ds = daystate.DayState.load(json.loads(json.dumps(ds.dump())))          # and across a restart
    os.makedirs(config.LEARN_DIR, exist_ok=True)
    daystate.save_day(ds)
    got = json.load(open(daystate.levels_path(), encoding="utf-8"))["2026-12-24"]
    assert (got["hi"], got["lo"], got["close"]) == (25700.0, 25600.0, 25650.0)


def test_the_calibrated_forecast_has_no_steps():
    import numpy as np
    from apex.predict.models import Calibrator
    c = Calibrator()
    assert c.smooth(0.37) == pytest.approx(0.37)                            # nothing learned: unchanged
    rng = np.random.default_rng(1)
    p = rng.uniform(0.2, 0.8, 4000)
    c.update(p, rng.uniform(size=4000) < np.where((p * 20).astype(int) % 2, p + .15, p - .15))   # neighbouring bins disagree
    x = np.arange(0.2, 0.8, 0.0005)
    step = lambda f: max(abs(np.diff([f(v) for v in x])))
    assert step(c.one) > 0.1 and step(c.smooth) < 0.01


# ---- F: the first seconds, and the retest fillers ----
def test_the_last_price_before_the_open_is_not_the_days_first_price():
    o = types.SimpleNamespace()
    at = lambda s, px: (setattr(o, "now_dt", dt.datetime.fromtimestamp(T0 + s, config.IST)), EM.Engine._pre_open_px(o, px))[1]
    assert at(-5, 25658.3) is False                          # before the open: only remembered
    assert at(0, 25658.3) and at(1, float("nan")) is False and at(3, 25658.3)
    assert at(4, 25675.8) is False and at(5, 25658.3) is False      # the first real price ends it, also if the old level trades
    assert at(-5, 25658.3) is False and at(61, 25658.3) is False     # a price unchanged for a minute is the price


def test_the_forwards_first_seconds_are_not_lost():
    from apex.engine.impulse import ImpulseWindow
    o = types.SimpleNamespace(_spot_bad="", now_s=0.0, fwd=None, _fwd_t=None)
    o._reset_fwd = types.MethodType(EM.Engine._reset_fwd, o)
    o._fwd_fresh = types.MethodType(EM.Engine._fwd_fresh, o)
    o._spot_age = lambda snap: 0.1
    o._reset_fwd()
    for k in range(90):
        t = T0 + k
        o.now_s, o.now_dt, o._fwd_t = t, dt.datetime.fromtimestamp(t, config.IST), t
        spot = 25700.0 + k
        o._fwd_guess, o.fwd = k < 2, spot if k < 2 else spot + 40.0          # for two seconds no option pair quotes
        EM.Engine._feed_fwd(o, t, spot, {})
    assert [t for t, _ in o.fspot_hist] == [T0 + k for k in range(2, 90)] and not o._fwd_wait
    assert all(abs(p - (25700.0 + k)) < 1e-6 for k, (_, p) in enumerate(o.fspot_hist, 2))
    assert isinstance(o.impulse_f, ImpulseWindow) and o.impulse_f.t_first == T0 + 2


def test_a_filler_keeps_the_swings_best_and_leaves_no_mark_behind():
    b = _held("t28_fill")
    b.pos.update(fill=True, spot_in=25000.0)
    for k, sp in enumerate((25010.0, 25030.0, 25020.0)):
        c = _ctx(T0 + 3700 + k, 100.0, 0.2)
        c["spot"] = sp
        assert paper.check_exit(b, c) is None
    assert b.pos["best_spot"] == 25030.0
    assert "fill" in paper._SETUP_KEYS_ALL
