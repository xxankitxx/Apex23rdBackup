"""Constructed Summit transitions and fill evidence. No services or market data."""
import json
from datetime import datetime
from types import SimpleNamespace

import pytest

from apex import config
from apex.engine import conductor, paper, summit, summit_entry, summit_net, voice
from apex.engine.summit_policy import ManagedSummit


DAY = "2026-12-23"
EXPIRY = "2026-12-29"
KEY = f"NIFTY|OPT|{EXPIRY}|25000|CE"
OTHER = KEY[:-2] + "PE"


def _market():
    q = dict(key=KEY, id=0, bid=99., ask=100., age=.1, ltp=100.)
    snap = dict(depth_ns=[100900000000], recv_ns=[100900000000],
                aqty=[5000], bqty=[5000], apx=[[100.]], aq=[[5000]],
                bpx=[[99.]], bq=[[5000]])
    ctx = dict(now_s=101., now_dt=datetime(2026, 12, 23, 10), by_key={KEY: q},
               entry_snap=snap, entry_fid=None, fut=25000., spot=25000., w0=EXPIRY)
    pos = dict(key=KEY, id=0, strike=25000., rr="CE", entry=100., entry_ask=100., dir=1,
               lots=1, qty=config.LOT_SIZE, expiry=EXPIRY, trigger_t=100., t_in=101.,
               time_in="10:00:00", ep_type="SPOT-PULLBACK", pb={"origin": 24950.})
    return ctx, q, pos


@pytest.mark.parametrize("kind", ["buy", "sell"])
@pytest.mark.parametrize("bad", [dict(id=-1), dict(id=False), dict(key=OTHER), dict(key=None)])
def test_fill_receipt_never_borrows_another_contract(kind, bad):
    ctx, q, pos = _market()
    recorded = conductor._live_depth("conductor", pos, ctx, kind)
    assert recorded["levels"] == [[100. if kind == "buy" else 99., 5000]]
    q.update(bad)
    rejected = conductor._live_depth("conductor", pos, ctx, kind)
    assert rejected.get("error") and "levels" not in rejected
    assert rejected["book"] == "conductor" and rejected["key"] == KEY


@pytest.mark.parametrize("bad", [dict(id=False), dict(id=-1), dict(key=OTHER), dict(key=None), {}])
def test_same_instrument_required_for_cost_and_horizon(bad):
    ctx, q, pos = _market()
    b = paper.Book("conductor", {}, DAY)
    reading = dict(units=pos["qty"], buy=100., fee_day=DAY)
    if bad:
        q.update(bad)
    else:
        del q["key"]
    assert "missing" in summit_net.buy(b, ctx, q, pos)
    assert summit_net.depth_mark(ctx, q, pos, buy=True) is None
    assert "issue" in summit_entry.markout(ctx, KEY, reading, 100.8)


def test_reindexed_contract_can_still_be_priced_at_full_size():
    ctx, q, pos = _market()
    for values in ctx["entry_snap"].values():
        values.insert(0, 0)
    q["id"] = 1  # contract moved since the trigger
    b = paper.Book("conductor", {}, DAY)
    reading = dict(units=pos["qty"], buy=100., fee_day=DAY)
    assert summit_entry.markout(ctx, KEY, reading, 100.8)["post_horizon"]
    assert summit_net.buy(b, ctx, q, pos)["qty"] == 975
    assert summit_net.depth_mark(ctx, q, pos, buy=True) == 100.
    assert conductor._live_depth("conductor", pos, ctx, "buy")["levels"] == [[100., 5000]]
    ctx["entry_snap"]["aqty"][1] = 1
    assert "missing" in summit_net.buy(b, ctx, q, pos)
    assert summit_net.depth_mark(ctx, q, pos, buy=True) is None


@pytest.mark.parametrize("bad", [dict(trigger_t=None), dict(trigger_t=False), dict(trigger_t=-1.)])
def test_no_entry_cost_claim_without_trigger(bad):
    ctx, q, pos = _market()
    b = paper.Book("conductor", {}, DAY)
    assert summit_net.buy(b, ctx, q, pos)["qty"] > 0
    assert summit_net.depth_mark(ctx, q, pos, buy=True) == 100.
    pos.update(bad)
    assert "missing" in summit_net.buy(b, ctx, q, pos)
    assert summit_net.depth_mark(ctx, q, pos, buy=True) is None


def test_voice_withdraws_invalidated_quote_in_same_second(monkeypatch):
    ctx, q, pos = _market()
    b = paper.Book("conductor", {}, DAY)
    b.pos = dict(pos, src=summit.FILL, exit_plan="premium", plan_day=DAY)
    e = SimpleNamespace(books={"conductor": b}, conductor=SimpleNamespace(
        policy="summit", members=[dict(book=summit.FILL)], features={"entry"}))
    v = voice.Voice()
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    v._record = v._conditions = v._avwap = v._side_now = lambda *a, **kw: None
    assert v.view(e, ctx)["hold"]["ret_pct"] == -1.
    q.update(age=7.)
    assert v.view(e, ctx)["hold"]["stale"] == "old"
    q.update(age=.1, key=OTHER)
    invalid = v.view(e, ctx)["hold"]
    assert invalid["stale"] == "no_bid" and invalid["ret_pct"] is None
    del q["key"]
    assert v.view(e, ctx)["hold"]["ret_pct"] is None
    q.update(key=KEY)
    assert v.view(e, ctx)["hold"]["ret_pct"] == -1.


@pytest.mark.parametrize("account,features,plan", [
    ("conductor", "entry_plan_pressure", "premium"),
    ("trial_summit", None, None),
    ("trial_plan_pressure", "plan_pressure", "premium"),
    ("trial_entry", "entry", "source"),
])
def test_restart_at_owner_and_fill_keeps_each_account_independent(monkeypatch, account, features, plan):
    ctx, q, pos = _market()
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    order = list(dict.fromkeys((*config.VARIANTS, "summit_turn")))
    policy = (ManagedSummit(DAY, order, account, features, log_dir="") if features else
              conductor.AdaptiveConductor(DAY, order, "summit", account, log_dir=""))
    src, cb = paper.Book(summit.FILL, {}, DAY), paper.Book(account, {}, DAY)
    cb.capital = 80000.
    src.pos = pos
    owner = cb.ctl["owner"] = dict(book=summit.FILL, t=100., key=KEY)
    check = bool(features and "entry" in features)
    if check:
        owner["entry_model"] = summit_entry.decision(dict(ctx, now_s=100.), KEY, cb.capital)
    cb = paper.Book.from_json(json.loads(json.dumps(cb.to_json())))
    assert policy.step(cb, {summit.FILL:src}, ctx)[0] == "entry"
    assert "owner" not in cb.ctl and "_restored_owner" not in cb.ctl
    held = paper.Book.from_json(json.loads(json.dumps(cb.to_json()))).pos
    assert held.get("exit_plan") == plan and held["src"] == summit.FILL
    assert held["live_buy"]["book"] == account and held["live_buy"]["levels"] == [[100., 5000]]
    assert held["qty"] == config.all_in_lots(cb.capital, held["entry"]) * config.LOT_SIZE
    assert held.get("entry_model") == owner.get("entry_model")
    if check:
        assert held["entry_model"]["action"] == "fallback" and held["entry_model"]["at"] == 100.
    cb.pos["pb"]["origin"] = 0.
    assert pos["pb"]["origin"] == 24950. and "entry_model" not in pos and "live_buy" not in pos


def test_restart_release_does_not_reuse_expired_entry_reading():
    ctx, q, pos = _market()
    order = list(dict.fromkeys((*config.VARIANTS, "summit_turn")))
    policy = ManagedSummit(DAY, order, "conductor", "entry_plan_pressure", log_dir="")
    src, cb = paper.Book(summit.FILL, {}, DAY), paper.Book("conductor", {}, DAY)
    cb.ctl["owner"] = dict(book=summit.FILL, t=100., key=KEY,
                           entry_model=dict(action="keep", at=100., veto=False))
    cb = paper.Book.from_json(json.loads(json.dumps(cb.to_json())))
    assert policy._await_fill(cb, {summit.FILL: src}, ctx, cb.ctl["owner"]) is None
    assert not cb.ctl and cb.pos is None and "restarted" in policy.reason
    src.pos = dict(pos, trigger_t=100.5)
    cb.ctl["owner"] = dict(book=summit.FILL, t=100.5, key=KEY)
    assert policy._await_fill(cb, {summit.FILL: src}, ctx, cb.ctl["owner"])[0] == "entry"
    assert cb.pos["entry_model"]["action"] == "fallback"
    assert cb.pos["entry_model"]["why"] == "trigger reading unavailable after restart"
