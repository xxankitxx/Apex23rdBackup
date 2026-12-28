"""Isolated accounting and public-contract checks. No live or recorded inputs."""
from types import SimpleNamespace

import pytest

from apex import buildstamp, config, engine_main
from apex.evidence_recorder import Recorder
from apex.engine import paper
from tests.test_ideas184_accounts import _round_trip
from tests.test_ideas184_surfaces import _ended


@pytest.mark.parametrize("field", ["fees_rs", "pnl_rs", "net_rs", "fill_in", "fill_out", "fill_exit", "fill_entry"])
def test_incomplete_receipt_never_claims_all_legs_verified(field):
    book, _, _, trade = _round_trip()
    trade.pop(field)
    stats = paper._account_totals([trade])
    assert stats["incomplete"] == 1
    if field in {"fees_rs", "pnl_rs", "net_rs"}:
        assert stats["ref_rs" if field == "pnl_rs" else field] is None
    result = engine_main.account_basis(book, True)
    assert result["basis"] == "net_unverified"
    assert result["estimated"] is None
    if field != "net_rs":
        assert stats["net_rs"] == -1576.25
        # docs/186 A10: a row without pnl_rs no longer raises in Book.stats; the account's own money is still published
        assert result["acct"]["net_rs"] == -1576.25
        if field == "pnl_rs":
            assert result["acct"]["ref_rs"] is None and book.stats()["unreadable"] == 1


def test_direction_disagreements_exclude_adjustments_missing_money_and_zero():
    _, _, _, t = _round_trip()
    a = paper._account_totals([t, dict(t, net_rs=15, pnl_rs=-2), dict(t, adjustment="recovered"),
                               dict(t, net_rs=0), dict(t, pnl_rs=None)])
    assert (a["rule_gain_cash_loss"], a["rule_loss_cash_gain"]) == (1, 1)
    assert (a["trades"], a["adj_n"], a["flat"]) == (4, 1, 1)


def test_unreadable_inactive_or_missing_basis_cannot_attest_to_an_order_book():
    bad = SimpleNamespace(stats=lambda: 1/0, pos=None)
    assert engine_main.account_basis(bad, True)["basis"] == "net_unverified"
    assert engine_main.account_basis(None, True, False)["basis"] == "inactive"
    bad = SimpleNamespace(stats=lambda: {}, pos={"true_fill": True, "fill_entry": 97})
    assert engine_main.account_basis(bad, True)["basis"] == "net_unverified"


def test_observer_receives_build_id_and_worker_without_extra_environment(monkeypatch):
    monkeypatch.setenv("TEST_UNRELATED", "ignored")
    monkeypatch.setattr(buildstamp, "stamp", lambda: {"id": "abcd1234"})
    env = Recorder.observer_env("1234")
    assert env["APEX_GATEWAY_BUILD_ID"] == "abcd1234"
    assert env["APEX_OBSERVER_NS"] == "1234" and "TEST_UNRELATED" not in env
    monkeypatch.setattr(buildstamp, "stamp", lambda: 1/0)
    assert "APEX_GATEWAY_BUILD_ID" not in Recorder.observer_env("1234")


@pytest.fixture
def four_cards(monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)


def test_published_buy_charge_is_separate_from_premium(four_cards):
    _, trade, state = _ended("TEST close")
    assert state["trades"][0]["buy_fee"] == trade["buy_fee"] == 67.59


@pytest.mark.parametrize("reload", [False, True])
def test_pressure_delay_survives_close_and_publication(reload, four_cards):
    _, _, state = _ended("SUMMIT opposing pressure", lambda p: p.update(
        pressure_delay=1.4, exit_trigger_t=159.6, exit_basis="visible_bid_vwap"), reload=reload)
    sale = state["trades"][0]
    assert sale["t_out"] - sale["pressure_delay"] == pytest.approx(sale["exit_trigger_t"] - 1)
