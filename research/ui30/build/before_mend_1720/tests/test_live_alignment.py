"""The LIVE panel compares filled positions only. No engine loop or market data needed."""

import copy
import json
from types import SimpleNamespace

import pytest

from apex.engine import alignment, conductor, paper, summit
from apex.engine_main import Engine


DAY = "2026-12-21"
LEAD, ORB, PULL, BRK, FILL = summit.LEAD, summit.ORB, summit.PULL, summit.BRK, summit.FILL


def fixture(side="CE", src=LEAD, features=()):
    names = (LEAD, ORB, PULL, BRK, FILL, "c20_9y", "trial_entry", "summit_turn", "edge_clock")
    c = SimpleNamespace(members=[dict(book=b) for b in names + (ORB,)], features=features, reason="", asof="")
    books = {b: paper.Book(b, {}, DAY) for b in names + ("conductor",)}
    books["conductor"].pos = dict(src=src, rr=side, key=f"NIFTY|OPT|2026-12-22|25200|{side}", t_in=100.)
    return c, books


@pytest.mark.parametrize("side,other", [("CE", "PE"), ("PE", "CE")])
def test_compare_open_positions_to_the_held_side_even_after_source_exits(side, other):
    c, books = fixture(side)
    books[LEAD].pos = dict(rr=other)  # The original source already reversed.
    books[ORB].pos = dict(rr=side, strike=25300, pending=dict(why="exit"))
    books[PULL].pos = dict(rr=other, strike=25150)
    books[BRK].trades.append(dict(rr=side, t_in=99, t_out=101))
    books[FILL].ctl["pending_entry"] = dict(key="awaiting fill", rr=side)
    before = copy.deepcopy({name: vars(book) for name, book in books.items()})
    result = alignment.view(c, books, DAY)
    assert {name: vars(book) for name, book in books.items()} == before
    assert result == dict(**books["conductor"].pos, source_instance=LEAD, rows=[
        dict(book=ORB, instance=ORB, state="for", rr=side, strike=25300, pending=False),
        dict(book=PULL, instance=PULL, state="against", rr=other, strike=25150, pending=False),
        dict(book=BRK, instance=BRK, state="neutral", rr=None, strike=None, pending=False),
        dict(book=FILL, instance=FILL, state="neutral", rr=None, strike=None, pending=True),
    ])
    books[ORB].pos = None
    books[FILL].pos = dict(rr=side)
    rows = alignment.view(c, books, DAY)["rows"]
    assert rows[0]["state"] == "neutral" and rows[3]["state"] == "for" and not rows[3]["pending"]


def test_actual_summit_membership_intersects_session_roster(tmp_path):
    _, books = fixture()
    c = conductor.AdaptiveConductor(DAY, list(books), "summit", "conductor", log_dir=str(tmp_path))
    rows = alignment.view(c, books, DAY)["rows"]
    assert {r["book"] for r in rows} == {ORB, PULL, BRK, FILL}
    c.members = [m for m in c.members if m["book"] != BRK]
    assert BRK not in {r["book"] for r in alignment.view(c, books, DAY)["rows"]}


def test_clock_substitution_exactly_once_and_source_provenance():
    c, books = fixture(features={"clock"})
    books[PULL].pos = dict(rr="PE", strike=25000)
    books["edge_clock"].pos = dict(rr="CE", strike=25200)
    rows = alignment.view(c, books, DAY)["rows"]
    assert [r["instance"] for r in rows] == [ORB, "edge_clock", BRK, FILL]
    assert rows[1]["book"] == PULL and rows[1]["state"] == "for"
    books["conductor"].pos.update(src=PULL, source_instance="edge_clock")
    result = alignment.view(c, books, DAY)
    assert result["source_instance"] == "edge_clock"
    assert [r["instance"] for r in result["rows"]] == [LEAD, ORB, BRK, FILL]


def test_shared_book_objects_do_not_get_multiple_votes():
    c, books = fixture()
    books[PULL] = books[ORB]
    books[FILL] = books[LEAD]
    rows = alignment.view(c, books, DAY)["rows"]
    assert [r["book"] for r in rows] == [ORB, BRK]
    del books[ORB], books[PULL]
    rows = alignment.view(c, books, DAY)["rows"]
    assert [r["book"] for r in rows if r["state"] == "unavailable"] == [ORB, PULL]


def test_historical_roster_not_projected_onto_old_regimes(monkeypatch):
    monkeypatch.setattr(conductor, "REGIME_V4_FROM", "2026-12-02")
    monkeypatch.setattr(conductor, "REGIME_NOISE_FROM", "2026-12-03")
    monkeypatch.setattr(summit, "FROM", "2026-12-16")
    c, books = fixture()
    for b in books.values():
        b.day = "2026-12-02"
    rows = alignment.view(c, books, "2026-12-02")["rows"]
    assert [r["book"] for r in rows] == [ORB, PULL]
    books["conductor"].day = "2026-11-30"
    assert alignment.view(c, books, "2026-11-30") is None


def test_unknown_session_is_not_todays_position():
    c, books = fixture()
    del books[ORB].day
    assert alignment.view(c, books, DAY)["rows"][0]["state"] == "unavailable"
    del books["conductor"].day
    assert alignment.view(c, books, DAY) is None


def test_no_votes_for_missing_wrong_day_or_malformed_positions():
    c, books = fixture()
    del books[ORB]
    books[PULL].pos = dict(rr="??")
    books[BRK].day = "2026-12-18"
    books[FILL].pos = dict(rr="PE", unresolved=1)
    assert [r["state"] for r in alignment.view(c, books, DAY)["rows"]] == ["unavailable"] * 4
    books[BRK].day = DAY
    books[BRK].pos = dict(rr="PE", strike=float("nan"))
    result = alignment.view(c, books, DAY)
    json.dumps(result, allow_nan=False)
    assert result["rows"][2]["strike"] is None


@pytest.mark.parametrize("bad", [dict(src="summit_turn"), dict(rr=""), dict(t_in=float("nan")),
                                 dict(key=None), dict(unresolved=101)])
def test_no_anchor_when_invalid(bad):
    c, books = fixture()
    books["conductor"].pos.update(bad)
    assert alignment.view(c, books, DAY) is None


def test_publication_same_contract_reentry_flat_pending_switch_and_isolated_failure(monkeypatch):
    eng = Engine.__new__(Engine)  # Just the serializer. No startup, feed or engine steps.
    eng.conductor, eng.books = fixture()
    eng.day, eng.champion = DAY, "conductor"
    cb = eng.books["conductor"]
    assert eng._conductor_view()["alignment"]["t_in"] == 100
    cb.pos["t_in"] = 110
    assert eng._conductor_view()["alignment"]["t_in"] == 110
    eng.champion = "other"
    assert eng._conductor_view()["alignment"] is None
    eng.champion = "conductor"
    faults = []
    eng._fault = faults.append
    monkeypatch.setattr(alignment, "view", lambda *_: 1 / 0)
    assert eng._conductor_view()["alignment"] is None
    assert faults == ["conductor alignment"]
    cb.pos = None
    cb.ctl["owner"] = dict(book=LEAD)
    result = eng._conductor_view()
    assert result["owner"] == LEAD and result["alignment"] is None and len(faults) == 1
