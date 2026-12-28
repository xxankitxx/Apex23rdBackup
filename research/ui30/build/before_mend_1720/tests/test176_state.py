"""Generated dashboard refreshes. No exchange, production files or background tasks."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

from apex import engine_main as em, table
from apex.engine import paper


@pytest.fixture
def engine(monkeypatch):
    e = em.Engine.__new__(em.Engine)
    e.watch = em.StraddleWatch()
    e.books = {k: paper.Book(k, {}, "") for k in ("B", "A", "C")}
    for b in e.books.values():
        b.trades.append(paper.ClosedTrade(pnl_pts=-1.25, pnl_rs=-125.0))
    e.clock = 0.0
    monkeypatch.setattr(em, "time", SimpleNamespace(monotonic=lambda: e.clock))
    return e


def check(e):
    e.clock += 1
    actual = e._slow_parts()["variants"]
    expected = sorted([b.stats() for b in e.books.values()], key=lambda s: -s["pnl_rs"])
    assert actual == table.dumps_part(expected)
    return actual


def test_refresh_validates_even_unchanged_trade_counts(engine):
    e = engine
    a = e.books["A"]
    first = check(e)
    assert check(e) is first
    a.p["rule"] = "different"  # rules do not enter the summary
    assert check(e) == first
    a.trades[0]["pnl_rs"] = 300.0
    assert e._slow_parts()["variants"] == first
    a.trades[0].update(pnl_pts=3.0)
    assert json.loads(check(e))[0]["wins"] == 1
    a.trades[0] |= {"pnl_rs": -125.0}
    assert [row["name"] for row in json.loads(check(e))] == ["B", "A", "C"]
    e.books = dict(reversed(list(e.books.items())))
    assert [row["name"] for row in json.loads(check(e))] == ["C", "A", "B"]
    a.pos = {"entry": 120.0}
    assert json.loads(check(e))[1]["open"] is True
    a.pos.clear()
    assert json.loads(check(e))[1]["open"] is False
    for capital in (1, 1.0, 0.0, -0.0, np.float64(1.0), float("nan"), float("inf")):
        a.capital = capital
        check(e)
    a.name = "Infinity } , { \u03bb"
    a.capital = 300.
    check(e)
    replacement = paper.Book("A", {}, "")
    replacement.trades.append(paper.ClosedTrade(pnl_pts=3.5, pnl_rs=350.0))
    e.books["A"] = replacement
    assert json.loads(check(e))[0]["pnl_rs"] == 350.0
    del e.books["A"]
    check(e)
    e.books.clear()
    assert check(e) == "[]"


def test_plain_trades_and_custom_summaries(engine, monkeypatch):
    e = engine
    check(e)
    b = e.books["B"]
    b.trades.append(dict(pnl_pts=-1.0, pnl_rs=-100.0))
    check(e)
    b.trades[1]["pnl_rs"] = 450.0
    assert json.loads(check(e))[0]["pnl_rs"] == 325.0
    nested = [1]
    e.books["A"].stats = lambda: dict(pnl_rs=987, data=nested)
    check(e)
    nested.append(2)
    assert json.loads(check(e))[0]["data"] == [1, 2]
    monkeypatch.setattr(paper.Book, "stats", lambda self: dict(name=self.name, pnl_rs=111))
    check(e)


def test_failure_leaves_previous_cache_private(engine, monkeypatch):
    e = engine
    first = check(e)
    b = e.books["A"]
    b.stats()["name"] = "changed outside the engine"
    assert check(e) is first
    cache = e._slow
    b.capital = 23456.7
    with monkeypatch.context() as patch:
        dumps = table.dumps_part

        def reject(obj):
            if type(obj) is list and obj and isinstance(obj[0], dict):
                raise ValueError("encoding failed")
            return dumps(obj)

        patch.setattr(table, "dumps_part", reject)
        e.clock += 1
        with pytest.raises(ValueError, match="encoding failed"):
            e._slow_parts()
    assert e._slow is cache
    assert check(e) != first
