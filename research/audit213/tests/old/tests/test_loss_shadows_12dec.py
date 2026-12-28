"""12 Dec (owner: "Yes, build both"; docs/129): the Breakout early-cut sister book and the switch account."""
import importlib.util
import os
from types import SimpleNamespace

from apex import config
from apex.engine import conductor as cond
from apex.engine import learning, paper
from apex.engine.council import noise_brk, noise_brk_ec

DAY = "2026-12-14"
_spec = importlib.util.spec_from_file_location("_thrust", os.path.join(os.path.dirname(__file__), "test_thrust_14nov.py"))
_thrust = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_thrust)


def test_both_are_registered_as_shadows_and_the_account_is_untouched():
    assert config.VARIANTS["ec_noise_brk"]["council"] == "noise_brk_ec" and "ec_noise_brk" in learning.SHADOW_BOOKS
    assert config.VARIANTS["conductor_fl"]["shadow_policy"] == "fl" and "conductor_fl" in learning.SHADOW_ACCOUNTS
    assert config.validate() == [] and callable(cond.offline_admit("fl"))
    assert "ec_noise_brk" not in cond.v4_books(DAY) and cond.REGIME_NOISE_BOOK == "noise_brk"
    live = [m["book"] for m in cond.Conductor(DAY, list(config.VARIANTS), log_dir="").members]
    fl = cond.AdaptiveConductor(DAY, list(config.VARIANTS), "fl", "conductor_fl", log_dir="")
    assert [m["book"] for m in fl.members] == live and "ec_noise_brk" not in live
    assert issubclass(noise_brk_ec.Strategy, noise_brk.Strategy) and noise_brk_ec.EC == {"WITHIN": 180, "DROP": 0.07}


def test_early_cut_sells_a_fast_faller_inside_three_minutes_only():
    held = lambda cls, bids: _thrust._held(cls, "2026-11-13", "2026-11-17", bids)
    fast = [100.0 - min(k, 80) * 0.1 for k in range(400)]                      # 7 % under at second 70
    hit = held(noise_brk_ec.Strategy, fast)
    assert hit is not None and hit[1] == "EARLY_CUT" and 68 <= hit[0] <= 72, hit
    base = held(noise_brk.Strategy, fast)
    assert base is None or base[1] != "EARLY_CUT"
    slow = [100.0 - min(k, 400) * 0.02 for k in range(600)]                    # 7 % under only at second 350: not this rule
    hit = held(noise_brk_ec.Strategy, slow)
    assert hit is None or hit[1] != "EARLY_CUT", hit
    shallow = [100.0 - min(k, 60) * 0.1 for k in range(400)]                   # 6 % under: kept
    hit = held(noise_brk_ec.Strategy, shallow)
    assert hit is None or hit[1] != "EARLY_CUT", hit


def test_switch_condition():
    key = lambda s: f"NIFTY|OPT|2026-12-15|25000|{s}"
    pos = {"src": "apex_edge", "key": key("PE"), "rr": "PE", "entry": 100.0}
    lead, other = {"book": "ts_c20_9y"}, {"book": "spot_orb45"}
    assert cond.flip_ok(pos, lead, {"key": key("CE")}, 98.0)
    assert not cond.flip_ok(pos, lead, {"key": key("CE")}, 100.0)               # not under its entry
    assert not cond.flip_ok(pos, lead, {"key": key("CE")}, None)                # no sale price
    assert not cond.flip_ok(pos, lead, {"key": key("PE")}, 98.0)                # the same side
    assert not cond.flip_ok(pos, other, {"key": key("CE")}, 98.0)               # not the leader's signal
    assert not cond.flip_ok(dict(pos, src="ts_c20_9y"), lead, {"key": key("CE")}, 98.0)   # the leader's own trade is never sold


def _rig(policy, monkeypatch, bid, held_src="apex_edge"):
    acc = (cond.AdaptiveConductor(DAY, list(config.VARIANTS), policy, "conductor_" + policy, log_dir="") if policy
           else cond.Conductor(DAY, list(config.VARIANTS), log_dir=""))
    put, call = "NIFTY|OPT|2026-12-15|25000|PE", "NIFTY|OPT|2026-12-15|25000|CE"
    pos = {"src": held_src, "key": put, "rr": "PE", "entry": 100.0, "qty": 65, "tier": 1}
    cb = SimpleNamespace(pos=pos, ctl={}, capital=100000.0, trades=[])
    books = {"ts_c20_9y": SimpleNamespace(pos={"trigger_t": 50.0, "t_in": 51.0, "entry": 150.0}, ctl={})}
    ctx = {"now_s": 51.0, "by_key": {put: {"ltp": bid + 0.2, "bid": bid, "age": 0.2}}}
    monkeypatch.setattr(acc, "_check", lambda *a, **k: None)
    monkeypatch.setattr(acc, "_log", lambda *a, **k: None)
    sold = []
    monkeypatch.setattr(paper, "close_trade", lambda cb_, ctx_, px, why, o: sold.append((px, why)) or {"pnl_rs": 0.0, "ret_pct": 0.0, "reason": why})
    lead = next((m for m in acc.members if m["book"] == "ts_c20_9y"), {"book": "ts_c20_9y", "tier": 1})
    return acc._takeover(cb, books, ctx, [(lead, {"key": call, "t": 50.0})], None, held_src), sold


def test_the_switch_account_sells_a_held_trade_under_its_entry_for_the_leaders_opposite_signal(monkeypatch):
    (ex, chosen), sold = _rig("fl", monkeypatch, 97.0)
    assert ex is not None and ex[0] == "exit" and chosen[0]["book"] == "ts_c20_9y" and sold == [(97.0, "TAKEOVER by ts_c20_9y")]
    (ex, chosen), sold = _rig("fl", monkeypatch, 103.0)                         # over its entry: kept
    assert ex is None and chosen is None and sold == []
    (ex, chosen), sold = _rig("fl", monkeypatch, 97.0, held_src="ts_c20_9y")    # the leader's own trade: kept
    assert ex is None and sold == []


def test_the_live_account_and_the_other_shadows_never_switch(monkeypatch):
    for pol in (None, "cy", "p1"):
        (ex, chosen), sold = _rig(pol, monkeypatch, 97.0)
        assert ex is None and chosen is None and sold == [], pol
