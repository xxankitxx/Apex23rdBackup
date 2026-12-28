"""Auditor E, gap 1 (finding A4): the REAL Voice.view on the worked true-fill trade. Prints; run with -s.

Real code exercised: conductor.AdaptiveConductor._open (true-fill buy), paper.close_trade (true-fill sale),
Voice.view -> Voice._view_non_council -> Voice._hold / _say_hold / _day, decision_commentary.summit_commentary / paragraph.
Stubbed (as tests/test_trading_169.py::test_same_second_voice_account_transitions does): Voice._record, _side_now,
_conditions, _avwap (side panels, not card lines). The engine object is a SimpleNamespace with real Books and the real
ManagedSummit policy object as eng.conductor. No engine, feed or gateway.
"""
import copy
import json
from types import SimpleNamespace as Box
from unittest.mock import patch

import pytest

from apex import config
from apex.engine import conductor, paper, summit, voice
from tests.test_truefill_23dec import DAY, KEY, _account, _market
from tests.test_trading_169 import _lead


def P(*a):
    print("  >>", *a)


def show(tag, out):
    print(f"\n  ---- {tag} ----")
    P("mode:", out.get("mode"))
    P("headline:", out.get("headline"))
    for i, ln in enumerate(out.get("lines") or []):
        P(f"line[{i}]:", ln)
    P("commentary:", out.get("commentary"))
    P("closed:", out.get("closed"))
    P("day:", out.get("day"))
    h = out.get("hold") or {}
    if h:
        P("hold: entry", h.get("entry"), "bid", h.get("bid"), "ret_pct", h.get("ret_pct"), "level", h.get("level"),
          "nearest", h.get("nearest"), "mark_basis", h.get("mark_basis"), "keys with fill/net/fee:",
          [k for k in h if any(w in k for w in ("fill", "net", "fee", "acct", "cost"))])
    blob = json.dumps(out, default=str)
    for needle in ("I sold at 103.00 (+6.2 %)", " % now", "My floor is above my entry: this trade can no longer lose much",
                   "after charges", "charges", "account", "net", "100.17", "100.1667", "1,576", "1576", "-1.7", "paid"):
        P(f"   contains {needle!r}:", needle in blob)


def _rig(src, live):
    ctx, q, pos = _market()
    ctx.update(blackout={}, advisors={})
    policy, _ = _account(DAY)
    cb = paper.Book(conductor.BOOK, {}, DAY)
    held = policy._open(cb, pos, ctx, dict(book=src, t=100., key=KEY))
    books = {name: paper.Book(name, config.VARIANTS.get(name, {}), DAY) for name in (*conductor.account_books(DAY), "summit_turn")}
    books[conductor.BOOK] = cb
    eng = Box(books=books, conductor=_lead())
    v = voice.Voice()
    v._record = v._side_now = v._conditions = v._avwap = lambda *a, **k: None
    return ctx, q, cb, eng, v, held


@pytest.mark.parametrize("live", [True, False], ids=["LIVE summit commentary", "plain paragraph"])
def test_voice_card_for_the_worked_trade(live):
    with patch.object(config, "SUMMIT_LIVE_PARALLEL", live):
        ctx, q, cb, eng, v, held = _rig(summit.LEAD, live)
        P("account position: src", held.get("src"), "exit_plan", held.get("exit_plan"), "entry", held["entry"],
          "fill_entry", held.get("fill_entry"), "buy_fee", held.get("buy_fee"), "qty", held["qty"], "lots", held.get("lots"),
          "true_fill", held.get("true_fill"))
        # (b) holding: bid 99 is above the rule entry 97 and below the 100.1667 the account paid
        q.update(bid=99., ask=99.05, ltp=99., age=.1)
        ctx["now_s"] = 120.
        out = v.view(eng, ctx)
        show("(b) HOLDING, bid 99.00 (rule entry 97.00, account paid 100.1667)", out)
        qty = held["qty"]
        P("   truth: account now, sold at the top bid, before sale charges =",
          round(99. * qty - held["fill_entry"] * qty - held["buy_fee"], 2), "Rs =",
          round(100 * (99. / held["fill_entry"] - 1), 2), "% ; card says", out["hold"]["ret_pct"], "%")

        # (c) PROTECTED: the Leader's own profit floor as the council adapter publishes it into pos['rules'] and
        # conductor._follow mirrors it to the account position (conductor.py:919). Floor 98.00 is above the rule entry
        # 97 and below the account's 100.1667. NEAR wins within 4 % of entry (3.88), so the bid must be > 101.88.
        cb.pos["rules"] = {"book": "council", "mode": "normal", "sl_pct": 15.0, "sl_px": 82.45, "held_s": 30.,
                           "clock_left_s": 4800., "flat_at": "15:20", "peak_bid": 102.5, "peak_pct": 5.67,
                           "floor_px": 98.0, "floor_kind": "BE_LOCK", "be_arm_pct": 5.0}
        q.update(bid=102., ask=102.05, ltp=102.)
        v2 = voice.Voice()
        v2._record = v2._side_now = v2._conditions = v2._avwap = lambda *a, **k: None
        ctx["now_s"] = 130.
        out = v2.view(eng, ctx)
        show("(c) floor 98.00 (>= rule entry 97, < paid 100.17), bid 102.00", out)
        net_at_floor = 98. * qty - held["fill_entry"] * qty - held["buy_fee"]
        P("   truth: a sale AT the 98.00 floor leaves the account", round(net_at_floor, 2), "Rs before sale charges")
        # same floor, bid between rule entry and price paid: which level?
        q.update(bid=99.5, ask=99.55, ltp=99.5)
        v3 = voice.Voice()
        v3._record = v3._side_now = v3._conditions = v3._avwap = lambda *a, **k: None
        ctx["now_s"] = 131.
        out = v3.view(eng, ctx)
        show("(c2) floor 98.00, bid 99.50 (between rule entry and price paid)", out)
        cb.pos.pop("rules")

        # (a) just after the close: the worked sale (rule exit 103, account sold 650@99 + 325@98.50)
        ctx["now_s"] = 160.
        q.update(bid=99., ask=100., ltp=103., age=.1)
        ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
        t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
        P("closed row: exit", t["exit"], "ret_pct", t["ret_pct"], "pnl_rs", t["pnl_rs"], "fill_entry", t.get("fill_entry"),
          "fill_exit", t.get("fill_exit"), "fees_rs", t.get("fees_rs"), "net_rs", t.get("net_rs"), "true_fill", t.get("true_fill"),
          "capital", cb.capital)
        assert t["net_rs"] == -1576.25
        ctx["now_s"] = 161.
        out = v.view(eng, ctx)
        show("(a) 1 s AFTER THE CLOSE", out)
        ctx["now_s"] = 285.
        out = v.view(eng, ctx)
        P("125 s later: closed key present:", "closed" in out, "| first line:", (out.get("lines") or [None])[0])
