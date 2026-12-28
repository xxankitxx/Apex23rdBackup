"""17 Dec evening (owner: "Make that conductor live which has the least number of loss trades and least number of
losing days but maximum profits"; docs/147, research/rest17dec/pick.py). From 18 Dec the LIVE account also has
 1. rest_brk: the Breakout book gives the account no trade for 60 minutes after the account lost in a Breakout trade;
 2. the level-rejection check for every book but the Leader (a waiting signal is handed the index level).
The account as it traded on 17 Dec runs on as the shadow conductor_s17. The volatility rule stays off."""
import pytest

from apex import config, engine_main
from apex.engine import conductor as cond
from apex.engine import learning
from apex.engine import summit as S
from tests.test_summit_16dec import DAY, NOW, Env, no, tr

NEW, OLD = "2026-12-18", "2026-12-17"
ORDER = list(S.BOOKS)


@pytest.fixture(autouse=True)
def _as_shipped(monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {"iv_line": "2026-12-17"})
    monkeypatch.setattr(config, "SUMMIT_RULES_ON", {"rest_brk": NEW})
    monkeypatch.setattr(config, "SUMMIT_LEVEL_ALL_FROM", NEW)


def live(day=NEW):
    return S.rules_for("summit", day)


# ── the Breakout rest ───────────────────────────────────────────────────────────
def test_breakout_rests_an_hour_after_its_own_loss_either_side():
    lost = [tr(S.BRK, "PE", -5000.0, 11)]                       # the account's Breakout put lost, 11 minutes ago
    assert "Breakout book rests 60 min" in no(S.BRK, "PE", lost, rules=live())
    assert "Breakout book rests 60 min" in no(S.BRK, "CE", lost, rules=live())        # the other side too
    assert "Breakout book rests" in no(S.BRK, "PE", [tr(S.BRK, "PE", -5000.0, 59)], rules=live())
    assert no(S.BRK, "PE", [tr(S.BRK, "PE", -5000.0, 61)], rules=live()) is None      # the hour is over
    assert "Breakout book rests" in no(S.BRK, "PE", [tr(S.BRK, "PE", 0.0, 5)], rules=live())   # a flat trade counts as a loss, as everywhere


def test_only_the_breakout_book_and_only_its_own_loss():
    lost = [tr(S.BRK, "PE", -5000.0, 11)]
    for b in (S.ORB, S.PULL):
        assert no(b, "PE", lost, rules=live()) is None                                # the other books do not rest on it
    assert no(S.BRK, "PE", [tr(S.BRK, "PE", 4000.0, 11)], rules=live()) is None       # after a win: no rest
    assert no(S.BRK, "PE", [tr(S.PULL, "PE", -5000.0, 11)], rules=live()) is None     # another book's loss: no rest
    assert no(S.BRK, "PE", [tr(S.ORB, "CE", -5000.0, 11)], rules=live()) is None


def test_the_rule_joins_the_live_account_on_18_dec_and_no_earlier_day():
    assert live(NEW) == tuple(r for r in S.SUMMIT_RULES if r != "iv_line") + ("rest_brk",)
    assert "rest_brk" not in live(OLD) and "rest_brk" not in live("2026-12-16") and "rest_brk" not in S.SUMMIT_RULES
    assert "iv_line" not in live(NEW)                                                 # the volatility rule stays off
    assert no(S.LEAD, "PE", env=Env(iv=13.4), rules=live()) is None
    assert S.exit_rules_for("summit", NEW) == ("late_take",)
    lost = [tr(S.BRK, "PE", -5000.0, 11)]
    assert no(S.BRK, "PE", lost, rules=live(OLD)) is None                             # 17 Dec as it was: the second Breakout trade is taken
    assert "rest_brk" not in S.rules_for("alpha", NEW) and S.rules_for("alpha", NEW) == S.ALPHA_RULES
    lines = S.describe("summit", NEW)
    assert any("added by the owner" in x and "rest_brk" in x for x in lines) and any("level-rejection check works for every book" in x for x in lines)
    assert not any("added by the owner" in x or "level-rejection" in x for x in S.describe("summit", OLD))


def test_the_owner_can_switch_either_change_off(monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_RULES_ON", {"rest_brk": "9999-12-31"})
    assert "rest_brk" not in live(NEW)
    monkeypatch.setattr(config, "SUMMIT_RULES_ON", {"rest_brk": NEW})
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {"iv_line": "2026-12-17", "rest_brk": "2026-12-19"})
    assert "rest_brk" in live(NEW) and "rest_brk" not in live("2026-12-19") and S.unknown_off() == []
    monkeypatch.setattr(config, "SUMMIT_RULES_ON", {})
    assert "rest_brk" not in live(NEW)


def test_the_shadow_s17_is_the_account_as_it_traded_on_17_dec():
    assert S.rules_for("s17", NEW) == live(OLD) == tuple(r for r in S.SUMMIT_RULES if r != "iv_line")
    assert S.exit_rules_for("s17", NEW) == ("late_take",) and S.describe("s17", NEW)[0].startswith("conductor_s17")
    v = config.VARIANTS["conductor_s17"]
    assert v["conductor"] is True and v["shadow_policy"] == "s17" and v.get("twin") is True
    assert "conductor_s17" in learning.SHADOW_ACCOUNTS and "conductor_rest" not in config.VARIANTS and "conductor_rest" not in learning.SHADOW_ACCOUNTS


# ── the level-rejection check for every book ────────────────────────────────────
def _acct(day, policy="summit", name="conductor"):
    return cond.AdaptiveConductor(day, ORDER, policy, name, log_dir="")


class _Book:
    def __init__(self, trades):
        self.trades = trades


def _admit_regime_part(monkeypatch, acct, book, side, closed, spot, why=""):
    """what regime_admit is handed and answers, with the summit rules after it stubbed to 'take'."""
    monkeypatch.setattr(S, "refuse", lambda *a, **k: None)
    monkeypatch.setattr(S, "LiveEnv", lambda *a, **k: None)
    key = f"NIFTY|OPT|2026-12-22|25600|{side}"
    pe = {"key": key, "t": NOW, "rr": side, "why": why, "expiry": "2026-12-22"}
    m = next(x for x in acct.members if x["book"] == book)
    return acct._summit_admit(m, pe, _Book(closed), {}, {"now_s": NOW, "spot": spot, "by_key": {key: {"strike": 25600.0}}})


def _lost(src, side, mins_ago, spot):
    return dict(tr(src, side, -7000.0, mins_ago), spot_in=spot, rr=side, key=f"NIFTY|OPT|2026-12-22|25600|{side}", expiry="2026-12-22")


def test_the_filler_is_refused_beside_a_losing_trades_level_from_18_dec(monkeypatch):
    """17 Dec, the fifth trade: the Leader's put lost from 25618.95; the Filler's put came at 25619.95, 15 min later."""
    closed = [_lost(S.LEAD, "PE", 15, 25618.95)]
    new = _admit_regime_part(monkeypatch, _acct(NEW), S.FILL, "PE", closed, 25619.95)
    assert new is not None and "level rejection" in new
    assert _admit_regime_part(monkeypatch, _acct(NEW), S.FILL, "PE", closed, 25640.0) is None      # more than 5 points away: taken
    assert _admit_regime_part(monkeypatch, _acct(NEW), S.FILL, "CE", closed, 25619.95) is None     # the other side: taken
    assert _admit_regime_part(monkeypatch, _acct(NEW), S.FILL, "PE", [_lost(S.LEAD, "PE", 50, 25618.95)], 25619.95) is None   # 45 minutes are over


def test_on_17_dec_and_for_the_shadow_the_check_is_as_it_was(monkeypatch):
    closed = [_lost(S.LEAD, "PE", 15, 25618.95)]
    assert _admit_regime_part(monkeypatch, _acct(OLD), S.FILL, "PE", closed, 25619.95) is None     # live took it on 17 Dec
    assert _admit_regime_part(monkeypatch, _acct(NEW, "s17", "conductor_s17"), S.FILL, "PE", closed, 25619.95) is None
    assert _admit_regime_part(monkeypatch, _acct(NEW, "alpha", "conductor_alpha"), S.FILL, "PE", closed, 25619.95) is None


def test_a_missing_or_bad_index_level_never_stops_the_step(monkeypatch):
    closed = [_lost(S.LEAD, "PE", 15, 25618.95)]
    for bad in (None, 0.0, float("nan"), "x"):
        assert _admit_regime_part(monkeypatch, _acct(NEW), S.FILL, "PE", closed, bad) is None      # no level: the check cannot run, the trade is not refused by it


def test_the_leader_still_trades_as_itself(monkeypatch):
    """1 Dec (V4): the Leader is outside the level check; the pick does not change that."""
    closed = [_lost(S.PULL, "PE", 15, 25618.95)]
    assert _admit_regime_part(monkeypatch, _acct(NEW), S.LEAD, "PE", closed, 25619.95) is None
    assert "level rejection" in _admit_regime_part(monkeypatch, _acct(NEW), S.BRK, "PE", closed, 25619.95)
    assert "level rejection" in _admit_regime_part(monkeypatch, _acct(NEW), S.PULL, "PE", closed, 25619.95)


# ── the whole engine ────────────────────────────────────────────────────────────
@pytest.mark.parametrize("day,rest", [(NEW, True), ("2026-12-16", False)])
def test_the_engine_starts_the_picked_account_live_and_the_old_one_as_a_shadow(monkeypatch, day, rest):
    from tests import test_wp2
    monkeypatch.setattr(test_wp2, "EXP", "2026-12-22")
    lines = []
    monkeypatch.setattr(engine_main, "log", lambda x, *a, **k: lines.append(str(x)))
    rig = test_wp2.Rig("lp" + day[-2:], day)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        assert eng.conductor.policy == "summit" and eng.conductor.name == "conductor"
        assert ("rest_brk" in S.rules_for("summit", eng.conductor.day)) is rest
        sh = eng.shadow_conductors
        assert sh["conductor_s17"].policy == "s17" and "conductor_s17" in eng.books and "conductor_rest" not in eng.books
        assert [m["book"] for m in sh["conductor_s17"].members] == [m["book"] for m in eng.conductor.members] == list(S.BOOKS)
        assert sh["conductor_alpha"].policy == "alpha" and sh["conductor_four"].policy == "four"
        assert any("added by the owner" in x and "rest_brk" in x for x in lines) is rest
        rig.step(25240.0, 30)
        assert not any("could not start" in x for x in lines) and not any("Traceback" in x for x in lines)
    finally:
        rig.close()
