"""docs/186 display fixes, engine side (worker W3): A4/E1 voice card, A10/E2 damaged closed rows, A6 lost purchase
charge, A8 zero-net exit sound, C2 published hold limit, C5 no guessed Council flatten time. Display only: every test
drives the real Voice.view / Book.stats / Engine.tick on the rigs research/audit186 used. No engine, feed or gateway."""
import inspect
import json
import math
from datetime import datetime
from types import SimpleNamespace as NS
from unittest.mock import patch

import pytest

from apex import config, engine_main as em
from apex.engine import conductor, paper, summit, voice
from tests.test_ideas184_accounts import _round_trip
from tests.test_trading_169 import _lead
from tests.test_truefill_23dec import DAY, KEY, _account, _market


# ── A4 / E1: the voice card ──────────────────────────────────────────────────────────────────────────────────────────
def _voice():
    v = voice.Voice()
    v._record = v._side_now = v._conditions = v._avwap = lambda *a, **k: None
    return v


def _rig(src):
    ctx, q, pos = _market()
    ctx.update(blackout={}, advisors={})
    policy, _ = _account(DAY)
    cb = paper.Book(conductor.BOOK, {}, DAY)
    held = policy._open(cb, pos, ctx, dict(book=src, t=100., key=KEY))
    books = {name: paper.Book(name, config.VARIANTS.get(name, {}), DAY)
             for name in (*conductor.account_books(DAY), "summit_turn")}
    books[conductor.BOOK] = cb
    return ctx, q, cb, NS(books=books, conductor=_lead()), held


@pytest.mark.parametrize("live", [True, False])
def test_a4_voice_card_true_fill(live):
    with patch.object(config, "SUMMIT_LIVE_PARALLEL", live):
        ctx, q, cb, eng, held = _rig(summit.LEAD)
        assert held["true_fill"] and held["entry"] == 97. and held["fill_entry"] > 100.
        v = _voice()
        q.update(bid=99., ask=99.05, ltp=99., age=.1)      # above the rule entry, below the price paid
        ctx["now_s"] = 120.
        out = v.view(eng, ctx)
        h = out["hold"]
        assert h["true_fill"] is True and h["fill_entry"] == round(held["fill_entry"], 2)
        assert h["acct_ret_pct"] == round(100 * (99. / held["fill_entry"] - 1), 1) and h["acct_ret_pct"] < 0 < h["ret_pct"]
        assert "% on the rule entry now" in out["headline"] and "% now" not in out["headline"]
        assert f"account {h['acct_ret_pct']:+.1f} % at the top bid before charges" in out["headline"]

        # a floor above the rule entry (97) and below the price paid (100.17) is not "protected"
        rules = {"book": "council", "mode": "normal", "sl_pct": 15.0, "sl_px": 82.45, "held_s": 30., "clock_left_s": 4800.,
                 "flat_at": "15:20", "peak_bid": 102.5, "peak_pct": 5.67, "floor_px": 98.0, "floor_kind": "BE_LOCK",
                 "be_arm_pct": 5.0}
        cb.pos["rules"] = dict(rules)
        q.update(bid=102., ask=102.05, ltp=102.)
        ctx["now_s"] = 130.
        out = _voice().view(eng, ctx)
        assert out["hold"]["level"] != "PROTECTED"
        assert "My floor is above my entry" not in json.dumps(out)
        # a floor at or above the price paid still is
        cb.pos["rules"] = dict(rules, floor_px=100.5)
        q.update(bid=106., ask=106.05, ltp=106.)
        ctx["now_s"] = 131.
        out = _voice().view(eng, ctx)
        assert out["hold"]["level"] == "PROTECTED"
        cb.pos.pop("rules")

        ctx["now_s"] = 160.                                 # the worked sale: rule exit 103, the account sold lower
        q.update(bid=99., ask=100., ltp=103., age=.1)
        ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
        t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
        assert t["net_rs"] == -1576.25 and t["ret_pct"] > 6
        ctx["now_s"] = 161.
        out = v.view(eng, ctx)
        first = out["lines"][0]
        assert first.startswith("Rule exit 103.00 (+6.2 % at rule prices)") and "I sold at" not in json.dumps(out)
        assert first.endswith("Account −₹1,576 after charges.")                       # whole rupees since 25 Dec
        assert out["closed"]["net_rs"] == -1576.25 and out["closed"]["true_fill"] is True


def test_a4_sold_line_wording():
    t = dict(exit=103., ret_pct=6.186, time_out="10:02:40", reason="TEST exit")
    old = voice._sold_line(t)                               # not a true fill: the sentence it always was
    assert old.startswith("I sold at 103.00 (+6.2 %) at 10:02:40, ") and "Account" not in old and "Rule" not in old
    for bad in (None, "x", float("nan"), float("inf"), True):
        assert voice._sold_line(dict(t, true_fill=True, net_rs=bad)).endswith("Account cash result unknown.")
    assert voice._sold_line(dict(t, true_fill=True, net_rs=250.5)).endswith("Account +₹251 after charges.")
    assert voice._sold_line(dict(t, true_fill=True, net_rs=-0.3)).endswith("Account +₹0 after charges.")


def test_a4_legacy_hold_has_no_new_keys_or_words():
    h = dict(rr="CE", strike=24000., lots=3, ret_pct=2.1, peak_pct=None, exits=[], floor_arms_pct=None, level="HOLD")
    head, _ = voice.Voice._say_hold(h)
    assert head == "I hold 3 lots of the 24000 CE (CALL), +2.1 % now."
    head, _ = voice.Voice._say_hold(dict(h, true_fill=True, fill_entry=100.17, acct_ret_pct=-1.2))
    assert head == ("I hold 3 lots of the 24000 CE (CALL), +2.1 % on the rule entry now"
                    " · account -1.2 % at the top bid before charges.")


# ── A10 / E2: a damaged closed row must not stop the publish ─────────────────────────────────────────────────────────
def _engine(monkeypatch, books, champion):
    monkeypatch.setattr(em, "event_today", lambda *_: None)
    monkeypatch.setattr(em, "attach_quotes", lambda *_: None)
    logs = []
    monkeypatch.setattr(em, "log", logs.append)
    e = em.Engine.__new__(em.Engine)
    e.day = e.w0 = DAY
    e.now_dt, e.now_s = datetime(2026, 12, 23, 10), 1_800_000_000.
    e.mode, e.champion, e.books, e.ctx, e.lstate = "sim", champion, books, {}, {}
    e.events, e.oi_hist, e.iv_hist, e.key, e.opts, e.items = [], [], [], {}, [], [dict(kind="x", id=0, sym="S")]
    e.t = NS(c=lambda k: 0, set=lambda *a: None)
    e.m = NS(snap={"ltp": [1.], "close": [1.]}, ltp=None, change=lambda *_: None, k=0)
    e.heroes = lambda: []
    e.pressure = NS(view=lambda *_: None, chain_view=lambda *_: None)
    e.straddle = e.bank = e.lag = e.force = e.guard = NS(view=lambda *_: None)
    e.gex = NS(v=None)
    e.watch = NS(series=[], view=lambda series=False: {})
    for name in ("domino w1 loop_ms atm_iv_interp engine_ok_s last_reason advisors fut_id "
                 "_day_hi _day_lo eplog gates spot_id").split():
        setattr(e, name, None)
    e._ph, e._err_t, e._lap_t = {}, {}, 0.
    e.last_publish = -1e9
    e.frames = []
    e.blob = NS(write_state=lambda state, raw=None: e.frames.append((state, raw)))
    e.tick_nopublish = lambda: True
    return e, logs


def _books():
    policy, _ = _account(DAY)
    cb = paper.Book(conductor.BOOK, {}, DAY)
    cb, policy, _, _ = _round_trip(book=cb, policy=policy)
    other, _, _, _ = _round_trip()
    shadow = paper.Book("noise_brk", config.VARIANTS.get("noise_brk", {}), DAY)
    shadow.trades.append(paper.ClosedTrade(pnl_pts=2., pnl_rs=130., rr="CE", t_out=150.))
    shadow.trades.append(paper.ClosedTrade(pnl_pts=-1., pnl_rs=-65., rr="PE", t_out=155.))
    return {cb.name: cb, other.name: other, shadow.name: shadow}


def test_a10_healthy_rows_are_what_they_were():
    books = _books()
    b = books["noise_brk"]
    assert b.stats() == {"name": "noise_brk", "trades": 2, "wins": 1, "pnl_pts": 1.0, "pnl_rs": 65.0,
                         "capital": round(b.capital, 0), "win_rate": 50.0, "open": False}
    assert json.dumps(b.stats()) == json.dumps({"name": "noise_brk", "trades": 2, "wins": 1, "pnl_pts": 1.0,
                                                "pnl_rs": 65.0, "capital": round(b.capital, 0), "win_rate": 50.0,
                                                "open": False})
    assert all("unreadable" not in x.stats() for x in books.values())


@pytest.mark.parametrize("field", ["pnl_rs", "pnl_pts"])
@pytest.mark.parametrize("how", ["missing", None, "2.0", float("nan"), float("inf"), True])
def test_a10_damaged_row_is_counted_not_raised(field, how):
    b = _books()["noise_brk"]
    if how == "missing":
        del b.trades[0][field]
    else:
        b.trades[0][field] = how
    s = b.stats()
    assert (s["trades"], s["wins"], s["pnl_pts"], s["pnl_rs"], s["win_rate"], s["unreadable"]) == (2, 0, -1.0, -65.0, 0.0, 1)
    body, _ = em._variant_part({b.name: b}, None)
    assert json.loads(body)[0]["unreadable"] == 1
    assert em.account_basis(b, True)["basis"] == "net_unverified"


def test_a10_variant_sort_survives_a_row_without_a_total():
    class Odd(paper.Book):
        def stats(self):
            return {"name": self.name, "pnl_rs": None}
    books = _books()
    books["odd"] = Odd("odd", {}, DAY)
    names = [r["name"] for r in json.loads(em._variant_part(books, None)[0])]
    assert names[-1] == "odd" and len(names) == 4


@pytest.mark.parametrize("which,field", [("noise_brk", "pnl_rs"), ("noise_brk", "pnl_pts"), (conductor.BOOK, "pnl_rs"),
                                         (conductor.BOOK, "pnl_pts")])
def test_a10_every_book_still_publishes_after_one_damaged_row(monkeypatch, which, field):
    books = _books()
    e, logs = _engine(monkeypatch, books, conductor.BOOK)
    assert em.Engine.tick(e) and len(e.frames) == 1
    del books[which].trades[0][field]
    e._slow["t"] -= 5.
    for _ in range(5):
        e.last_publish = -1e9
        assert em.Engine.tick(e)
        e._slow["t"] -= 5.
    assert len(e.frames) == 6 and not logs
    rows = {r["name"]: r for r in json.loads(e.frames[-1][1]["variants"])}
    assert set(rows) == set(books) and rows[which]["unreadable"] == 1
    assert all("unreadable" not in r for n, r in rows.items() if n != which)


# ── A6: a lost purchase charge ───────────────────────────────────────────────────────────────────────────────────────
def test_a6_missing_buy_fee_closed_and_open():
    cb, _, _, t = _round_trip()
    assert cb.stats()["acct"]["incomplete"] == 0 and em.account_basis(cb, True)["basis"] != "net_unverified"
    for bad in ("missing", None, "x", float("nan"), True):
        cb2, _, _, t2 = _round_trip()
        if bad == "missing":
            del t2["buy_fee"]
        else:
            t2["buy_fee"] = bad
        assert cb2.stats()["acct"]["incomplete"] == 1
        assert em.account_basis(cb2, True)["basis"] == "net_unverified"
    for bad in ("missing", None, "x", float("nan"), float("inf"), True):
        ctx, q, pos = _market()
        policy, cb3 = _account(DAY)
        policy._open(cb3, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
        assert em.account_basis(cb3, True)["basis"] in ("net_order_book", "net_estimated")
        if bad == "missing":
            del cb3.pos["buy_fee"]
        else:
            cb3.pos["buy_fee"] = bad
        assert em.account_basis(cb3, True)["basis"] == "net_unverified"


# ── A8: the engine speaker ───────────────────────────────────────────────────────────────────────────────────────────
def test_a8_zero_net_true_fill_is_not_a_loss_sound():
    for net in (0.0, -0.0, 0, None, float("nan")):
        assert em.exit_is_flat(dict(true_fill=True, net_rs=net, pnl_pts=3.)) is True
    for net in (0.01, -0.01, -1576.25):
        assert em.exit_is_flat(dict(true_fill=True, net_rs=net, pnl_pts=0.)) is False
    assert em.exit_is_flat(dict(pnl_pts=0., net_rs=0.)) is False          # not a true fill: sound as before
    src = inspect.getsource(em.Engine._conductor_step).replace("\r\n", "\n")
    guard, play = "if not exit_is_flat(x):", 'audio.play("win" if (x["net_rs"] if x.get("true_fill")'
    assert guard in src and src.index(guard) < src.index(play)
    assert src[src.index(guard):src.index(play)].count("\n") == 1      # the sound sits directly under the guard


# ── C2 / C5: display fields of the published position ────────────────────────────────────────────────────────────────
def _published_pos(monkeypatch, src, **over):
    ctx, q, pos = _market()
    policy, cb = _account(DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    cb.pos.update(src=src, **over)
    before = dict(cb.pos)
    books = {cb.name: cb}
    for name in {src, summit.PULL, summit.FILL}:
        books.setdefault(name, paper.Book(name, config.VARIANTS.get(name, {}), DAY))
    e, logs = _engine(monkeypatch, books, cb.name)
    e.greek = {}
    assert em.Engine.tick(e), logs
    live = {k: v for k, v in cb.pos.items() if k != "mark_stale"}
    assert "max_hold_s" not in cb.pos and live == {k: v for k, v in before.items() if k != "mark_stale"}
    return e.frames[-1][0]["pos"]


def _limit(params, zero_dte=False):
    xs = [v for v in (params.get("max_hold_s") or 0, (params.get("dte0_max_hold_s") or 0) if zero_dte else 0) if v > 0]
    return min(xs) if xs else None


@pytest.mark.parametrize("plan,book", [("premium", summit.PULL), ("structure", summit.FILL)])
def test_c2_published_hold_limit_is_the_exit_plans_own(monkeypatch, plan, book):
    pos = _published_pos(monkeypatch, book, exit_plan=plan)
    want = _limit(config.VARIANTS[book], zero_dte=pos.get("expiry") == DAY.isoformat() if hasattr(DAY, "isoformat") else False)
    if want is None:
        assert "max_hold_s" not in pos
    else:
        assert pos["max_hold_s"] == want


def test_c2_no_limit_published_for_a_source_managed_position(monkeypatch):
    assert "max_hold_s" not in _published_pos(monkeypatch, summit.LEAD, exit_plan="source")


def test_c5_council_position_without_rules_has_no_guessed_flatten_time(monkeypatch):
    council = next(n for n, v in config.VARIANTS.items() if v.get("council"))
    pos = _published_pos(monkeypatch, council, exit_plan="source")
    assert "time_exit" not in pos
    pos = _published_pos(monkeypatch, council, exit_plan="source", rules={"flat_at": "15:20"})
    assert pos["time_exit"] == "15:20"
    plain = _published_pos(monkeypatch, summit.FILL, exit_plan="structure")
    assert isinstance(plain["time_exit"], str)                # every other position: as before


def test_voice_best_point_is_named_a_rule_figure_on_true_fill_days():
    """23 Dec live (docs/187 B1): "…account +1.2 % at the top bid before charges, best +13.1 %" read as the account's best."""
    import pathlib, re
    src = pathlib.Path(__file__).resolve().parents[1].joinpath("apex", "engine", "voice.py").read_text(encoding="utf-8")
    block = src[src.index('if h["peak_pct"] is not None:'):][:520]
    assert 'rule best' in block and re.search(r'if h\.get\("true_fill"\)', block)
