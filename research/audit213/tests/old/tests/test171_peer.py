"""Constructed holdings only. No engine, sockets or market data."""
from types import SimpleNamespace

import pytest

from apex.engine import alignment, summit


DAY = "2026-12-23"
ACCOUNTS = ("conductor", "trial_summit", "trial_plan_pressure", "trial_entry")
ROSTER = (summit.LEAD, summit.ORB, summit.PULL, summit.BRK, summit.FILL)


def fill(rr="CE"):
    return dict(rr=rr, strike=25000, key=f"NIFTY|OPT|2026-12-24|25000|{rr}", t_in=100,
                trigger_t=99, src=summit.LEAD, qty=65)


def fixture():
    names = ROSTER + ACCOUNTS + ("edge_clock",)
    books = {n: SimpleNamespace(day=DAY, name=n, pos=None, ctl={}) for n in names}
    c = SimpleNamespace(features=set(), members=[dict(book=n) for n in names])
    for account in ACCOUNTS:
        books[account].pos = fill()
    return c, books


@pytest.mark.parametrize("account", ACCOUNTS)
def test_account_aliased_under_peer_is_not_a_vote(account):
    c, books = fixture()
    books[summit.ORB] = books[account]
    result = alignment.view(c, books, DAY, True)
    assert result["expected"] == list(ROSTER[1:])
    assert [r["state"] for r in result["rows"]] == ["unavailable", "neutral", "neutral", "neutral"]


@pytest.mark.parametrize("invalid", [dict(stale=True), dict(adjustment=True), dict(t_in=0),
                                     dict(key="NIFTY|OPT|2026-12-22|25000|CE"),
                                     dict(key="NIFTY|OPT|2026-12-24|²|CE"),
                                     dict(trigger_t=101), dict(source_instance="")])
def test_invalid_anchor_withdraws_comparison(invalid):
    c, books = fixture()
    books["conductor"].pos.update(invalid)
    assert alignment.view(c, books, DAY, True) is None


@pytest.mark.parametrize("invalid", [dict(stale=True), dict(adjustment=True), dict(t_in=0),
                                     dict(key="NIFTY|OPT|2026-12-22|25000|CE"), dict(trigger_t=101),
                                     dict(qty=0), dict(qty=True)])
def test_invalid_peer_is_local(invalid):
    c, books = fixture()
    books[summit.ORB].pos = {**fill(), **invalid}
    rows = alignment.view(c, books, DAY, True)["rows"]
    assert [r["state"] for r in rows] == ["unavailable", "neutral", "neutral", "neutral"]


def test_alias_before_valid_book_does_not_displace_its_owner():
    c, books = fixture()
    books[summit.ORB] = books[summit.PULL]
    books[summit.PULL].pos = fill()
    rows = alignment.view(c, books, DAY, True)["rows"]
    assert [(r["book"], r["state"]) for r in rows if r["state"] == "for"] == [(summit.PULL, "for")]


def test_missing_trigger_does_not_turn_a_current_holding_into_a_stale_one():
    c, books = fixture()
    books["conductor"].pos["trigger_t"] = None
    assert alignment.view(c, books, DAY, True)["t_in"] == 100


@pytest.mark.parametrize("side", ["CE", "PE"])
def test_clock_reentry_and_marks_do_not_change_membership(side):
    c, books = fixture()
    c.features.add("clock")
    held = books["conductor"].pos = dict(fill(side), src=summit.PULL, source_instance="edge_clock",
                                        mark_stale=True)
    books[summit.LEAD].pos = fill(side)
    books[summit.ORB].pos = fill("PE" if side == "CE" else "CE")
    books[summit.FILL].ctl["pending_entry"] = dict(key=held["key"])
    for stamp in [100, 101]:
        held.update(t_in=stamp, trigger_t=stamp-0.1)
        a = alignment.view(c, books, DAY, True)
        assert a["t_in"] == stamp and a["source_instance"] == "edge_clock"
        assert a["expected"] == [summit.LEAD, summit.ORB, summit.BRK, summit.FILL]
        assert [r["state"] for r in a["rows"]] == ["for", "against", "neutral", "neutral"]
        assert a["rows"][-1]["pending"] is True
        books["edge_clock"].pos = None
