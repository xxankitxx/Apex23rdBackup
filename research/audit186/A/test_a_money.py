"""Auditor A scratch probes (docs/186). Prints observations; asserts only what must hold. Run with -s."""
import copy
import json
import math

import pytest

from apex import config, engine_main
from apex.engine import conductor, paper, summit, truefill, commentary
from apex.engine.voice import Voice
from apex.engine.summit_entry import fees
from tests.test_ideas184_accounts import _round_trip, _published
from tests.test_truefill_23dec import DAY, KEY, _account, _market


def P(*a):
    print("  >>", *a)


def test_01_worked_example_by_hand():
    cb, _, held, t = _round_trip()
    qty = held["qty"]
    buy_prem = 650 * 100. + 325 * 100.5
    sell_prem = 650 * 99. + 325 * 98.5
    bf = fees(qty, buy_prem, True, DAY)
    sf = fees(qty, sell_prem, False, DAY)
    P("qty", qty, "slices", config.slices(qty, DAY), "buy_prem", buy_prem, "sell_prem", sell_prem)
    P("buy fee", bf, "sell fee", sf, "sum", bf + sf, "round", round(bf, 2), round(sf, 2), round(round(bf, 2) + sf, 2))
    P("engine: fill_entry", held["fill_entry"], "buy_fee", held["buy_fee"], "fill_exit", t["fill_exit"],
      "fees_rs", t["fees_rs"], "net_rs", t["net_rs"], "capital", cb.capital, "pnl_rs", t["pnl_rs"])
    P("decomp", buy_prem - 97 * qty, 103 * qty - sell_prem, t["fees_rs"], (buy_prem - 97 * qty) + (103 * qty - sell_prem) + t["fees_rs"],
      "gap", t["pnl_rs"] - t["net_rs"])
    P("open at 99: rule", (99 - 97) * qty, "account", 99 * qty - (buy_prem + held["buy_fee"]))
    P("open at bid sweep (what the size could sell for):", sell_prem - (buy_prem + held["buy_fee"]))
    assert t["net_rs"] == -1576.25 and cb.capital == 98423.75


def test_02_missing_buy_fee_before_close_is_silent():
    """Position loses its buy_fee (damaged restart file). close_trade books zero purchase charge."""
    ctx, q, pos = _market()
    policy, cb = _account(DAY)
    held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    del cb.pos["buy_fee"]
    b_open = engine_main.account_basis(cb, True)
    P("OPEN, buy_fee missing -> basis", b_open["basis"], "estimated", b_open["estimated"])
    ctx["now_s"] = 160.; q.update(ltp=103.)
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
    a = cb.stats()["acct"]
    P("CLOSED: net_rs", t["net_rs"], "fees_rs", t["fees_rs"], "incomplete", a["incomplete"], "reconciled", a["reconciled"],
      "basis", engine_main.account_basis(cb, True)["basis"])


@pytest.mark.parametrize("val", [None, "x", "-1576.25", True, float("nan"), float("inf"), -0.0, 0, 0.004])
def test_03_net_values(val):
    cb, _, _, t = _round_trip()
    t["net_rs"] = val
    a = cb.stats()["acct"]
    P(repr(val), "-> wins/losses/flat/unknown", a["wins"], a["losses"], a["flat"], a["unknown"], "net", a["net_rs"],
      "incomplete", a["incomplete"], "rg_cl", a["rule_gain_cash_loss"], "basis", engine_main.account_basis(cb, True)["basis"])
    try:
        P("   exit note:", engine_main.account_exit_note(t))
    except Exception as e:  # noqa
        P("   exit note RAISES", type(e).__name__, e)
    try:
        P("   review:", commentary.review_of(dict(t, peak_pts=1.), None))
    except Exception as e:  # noqa
        P("   review_of RAISES", type(e).__name__, e)
    P("   voice day:", Voice._day(cb))


@pytest.mark.parametrize("field", ["pnl_rs", "pnl_pts"])
def test_04_legacy_stats_raise_on_damaged_row(field):
    cb, _, _, t = _round_trip()
    t.pop(field)
    try:
        cb.stats()
        P(field, "missing: stats OK")
    except Exception as e:  # noqa
        P(field, "missing: Book.stats RAISES", type(e).__name__, e)
    try:
        engine_main._variant_part({cb.name: cb}, None)
        P("  _variant_part OK")
    except Exception as e:  # noqa
        P("  _variant_part RAISES", type(e).__name__, e)
    t[field] = None
    try:
        cb.stats()
        P(field, "None: stats OK")
    except Exception as e:  # noqa
        P(field, "None: Book.stats RAISES", type(e).__name__, e)
    try:
        P("  voice day:", Voice._day(cb))
    except Exception as e:  # noqa
        P("  voice RAISES", type(e).__name__, e)


def test_05_divergence_edges():
    _, _, _, t = _round_trip()
    cases = {
        "rule gain, cash zero": dict(t, pnl_rs=276.25, net_rs=0.0),
        "rule zero, cash loss": dict(t, pnl_rs=0.0, pnl_pts=0.0, net_rs=-276.25),
        "rule gain, cash loss": dict(t),
        "rule gain (string net)": dict(t, net_rs="-5"),
        "rule gain, cash loss, UNPRICED both legs": dict(t, fill_in="ltp", fill_out="ltp", pnl_rs=100., net_rs=-150.),
        "rule gain, cash loss, incomplete (no fill_out)": {k: v for k, v in dict(t).items() if k != "fill_out"},
        "pts 0.0 but rs>0 (0.004 pts)": dict(t, pnl_pts=0.0, pnl_rs=3.9, net_rs=-270.),
    }
    for name, row in cases.items():
        a = paper._account_totals([row])
        P(name, "-> rg_cl", a["rule_gain_cash_loss"], "rl_cg", a["rule_loss_cash_gain"], "| summit.loss(rule) =",
          summit.loss(row), "| acct W/L/F", a["wins"], a["losses"], a["flat"], "incomplete", a["incomplete"])


def test_06_cache_invalidation():
    cb, _, _, t = _round_trip()
    a0 = cb.stats()["acct"]["net_rs"]
    t["net_rs"] = 10.
    P("setitem ->", cb.stats()["acct"]["net_rs"])
    dict.__setitem__(t, "net_rs", -99.)             # a write that bypasses ClosedTrade
    P("dict.__setitem__ bypass ->", cb.stats()["acct"]["net_rs"], "(stale if 10.0)")
    paper.touch(t)
    P("after touch ->", cb.stats()["acct"]["net_rs"])
    # replace a row by another object, same length
    cb.trades[0] = paper.ClosedTrade(dict(t, net_rs=-5.))
    P("replace row ->", cb.stats()["acct"]["net_rs"])
    cb.trades[0] = dict(t, net_rs=-6.)              # plain dict
    P("plain dict row ->", cb.stats()["acct"]["net_rs"], "cached?", "_stats" in cb.__dict__ and cb._stats[0])
    # JSON reload
    b2 = paper.Book.from_json(json.loads(json.dumps(cb.to_json())))
    P("reload ->", b2.stats()["acct"]["net_rs"], type(b2.trades[0]).__name__)
    c1 = b2._stats_totals(); c2 = b2._stats_totals()
    P("cache hit after reload (same tuple object):", c1 is c2)
    # does the conductor's post-close rewrite cost one recompute only?
    b2.trades[0]["hold_s"] = 1
    c3 = b2._stats_totals(); c4 = b2._stats_totals()
    P("after rewrite: new tuple", c3 is not c2, "then hit", c3 is c4)


def test_07_open_position_cases():
    for label, kw, spoil in (("sweep", {}, None), ("touch", dict(asks=((100., 130),)), None), ("ltp", {}, "noq")):
        ctx, q, pos = _market(**kw)
        policy, cb = _account(DAY)
        if spoil:
            ctx["by_key"] = {}
        held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
        r = engine_main.account_basis(cb, True)
        P(label, "open: basis", r["basis"], "est", r["estimated"], "open_fill_in", r["open_fill_in"], "acct", r["acct"],
          "| fill_entry", held["fill_entry"], "buy_fee", held["buy_fee"], "qty", held["qty"], "fill_in_age", held.get("fill_in_age"))
    # non-true-fill pos on a true day
    cb = paper.Book("trial_summit", {}, DAY); cb.pos = dict(entry=97., qty=975)
    P("legacy open pos on true day:", engine_main.account_basis(cb, True)["basis"])
    cb.pos = dict(true_fill=True, fill_in="sweep", fill_entry=float("nan"))
    P("nan fill_entry:", engine_main.account_basis(cb, True)["basis"])
    cb.pos = dict(true_fill=True, fill_in="sweep", fill_entry="100")
    P("string fill_entry:", engine_main.account_basis(cb, True)["basis"])
    cb.pos = [1]
    try:
        P("list pos:", engine_main.account_basis(cb, True)["basis"])
    except Exception as e:  # noqa
        P("list pos RAISES", type(e).__name__, e)


def test_08_recovery_and_mixed():
    cb, policy, _, first = _round_trip()
    cb, policy, _, second = _round_trip(book=cb, policy=policy, exit_px=110.)
    second["adjustment"] = "recovery"
    a = cb.stats()["acct"]
    P("adj: basis", engine_main.account_basis(cb, True)["basis"], "adj_rs", a["adj_rs"], "day_rs", a["day_rs"], "net_rs", a["net_rs"],
      "legs", a["legs"], "truefill.legs", truefill.legs(cb.trades))
    P("adj exit text:", engine_main.conductor_exit_text(dict(second, src="x"), cb.capital))
    P("voice day:", Voice._day(cb))
    # mixed: a legacy row in a true-fill book
    cb.trades.append(paper.ClosedTrade(pnl_pts=2., pnl_rs=130., rr="CE"))
    a = cb.stats()["acct"]
    P("mixed: basis", engine_main.account_basis(cb, True)["basis"], "legacy_n", a["legacy_n"], "legacy_rs", a["legacy_rs"],
      "reconciled", a["reconciled"], "residual", a["residual_rs"])
    P("mixed voice day:", Voice._day(cb))
    # adjustment whose row is true_fill but net missing
    second.pop("net_rs")
    a = cb.stats()["acct"]
    P("adj with no net: adj_rs", a["adj_rs"], "day_rs", a["day_rs"], "reconciled", a["reconciled"], "incomplete", a["incomplete"],
      "basis", engine_main.account_basis(cb, True)["basis"])


def test_09_legacy_keys_identical_and_csv():
    """Legacy stats keys for a true-fill book equal what the pre-184 formula gives."""
    cb, policy, _, _ = _round_trip()
    cb, policy, _, _ = _round_trip(book=cb, policy=policy, exit_px=95.)
    row = cb.stats()
    pts = [t["pnl_pts"] for t in cb.trades]
    wins = [x for x in pts if x > 0]
    old = {"name": cb.name, "trades": len(pts), "wins": len(wins), "pnl_pts": round(sum(pts), 2),
           "pnl_rs": round(sum(t["pnl_rs"] for t in cb.trades), 0), "capital": round(cb.capital, 0),
           "win_rate": round(100.0 * len(wins) / len(pts), 1), "open": False}
    assert {k: row[k] for k in old} == old
    P("legacy keys identical:", old)
    P("row key order:", list(row))


def test_10_zero_net_engine_speaker_vs_text():
    cb, _, _, t = _round_trip()
    for net in (0.0, -0.0, 0.004, -0.004, None):
        x = dict(t, net_rs=net, src="s")
        try:
            snd = "win" if (x["net_rs"] if x.get("true_fill") else x["pnl_pts"]) > 0 else "loss"
        except Exception as e:  # noqa
            snd = "RAISES " + type(e).__name__
        P(repr(net), "engine speaker:", snd, "| text:", engine_main.account_exit_note(x))


def test_11_published_wire_for_worked_example(monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    policy, _ = _account(DAY)
    cb = paper.Book(conductor.BOOK, {}, DAY)
    cb, policy, held, t = _round_trip(book=cb, policy=policy)
    w = _published(cb, policy)
    P("book:", json.dumps(w["book"]))
    P("row keys:", sorted(w["row"]))
    P("row basis:", w["row"]["basis"], "gross", w["row"]["gross"], "fills", w["row"]["fills"])
    P("event:", w["event"])
    P("trade row:", json.dumps({k: v for k, v in w["trades"][0].items() if v is not None}))
    open(__file__.replace("test_a_money.py", "wire_worked.json"), "w", encoding="utf-8").write(json.dumps(w))
    open(__file__.replace("test_a_money.py", "held_worked.json"), "w", encoding="utf-8").write(json.dumps(held, default=str))
