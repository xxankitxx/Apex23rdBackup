"""Changes to completed rows must invalidate order-sensitive caches."""
import json
from copy import deepcopy

from apex.engine import indpanel, paper


def trade(x):
    return paper.ClosedTrade(pnl_pts=x, pnl_rs=x * 65., ret_pct=x, key="CE",
                             entry=100., exit=100.+x, t_out=22., reason="sample")


def test_same_count_replacement_and_reordering(monkeypatch):
    for name in ("_TRADE_JSON", "_BOOK_HEAD_CACHE", "_BOOK_TRADES_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, name, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})
    b = paper.Book("row", {}, "2026-12-22")
    b.trades = [trade(x) for x in (1., 2., 3., 4.)]
    # The first book gets the rolling audit. Test the other book as a cache hit.
    a = paper.Book("first", {}, b.day)
    a.trades = [trade(1.) for _ in range(64)]
    books = {a.name: a, b.name: b}
    cache = {}

    def check():
        actual = paper._books_text(books, b.day)
        assert json.loads(actual)[b.name]["trades"] == list(map(dict, b.trades))
        assert b.stats()["pnl_rs"] == round(sum(t["pnl_rs"] for t in b.trades), 0)
        args = (books, a.name, None)
        assert indpanel.shadow_view(*args, now_s=21, cache=cache) == indpanel.shadow_view(*args, now_s=21)
    check()
    b.trades[1] = trade(-9.)
    check()
    b.trades[1:3] = reversed(b.trades[1:3])
    check()
    b.trades[2].update(reason="new", pnl_rs=1098.5)
    check()
    b.trades[2] = deepcopy(b.trades[2])
    check()
    b.trades[2].__init__(pnl_rs=1198.5)
    check()


def test_shadow_refreshes_views_and_unversioned_rows():
    b = paper.Book("X", {}, "2026-12-21")
    b.trades = [trade(2.), trade(-3.)]
    rec = {"books": {"X": {"all": {"n": 3, "won": 2, "sum": 15}}}}
    cache = {}
    def read(accounts=(), count=2):
        return indpanel.shadow_view({"X": b}, "Y", rec, accounts, 1., count, cache)["rows"][0]
    assert len(read()["trades"]) == 2
    rec["books"]["X"]["all"]["won"] = 1
    v = read(("X",), 1)
    assert v["rec"]["won"] == 1 and v["kind"] == "account" and len(v["trades"]) == 1
    b.trades = [dict(t) for t in b.trades]
    b.trades[-1]["reason"] = "corrected"
    assert read()["trades"][0]["why"] == "corrected"
