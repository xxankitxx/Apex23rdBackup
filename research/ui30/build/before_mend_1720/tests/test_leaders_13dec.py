"""13 Dec: the day's three best books and where each stands against the account's trade (apex/engine/tradecard/leaders.py)."""
import time

from apex import book_names
from apex.engine.tradecard import leaders as L, stat


def row(key, pnl=0.0, n=0, lost=0, won=0, pos=None, last=None, acct=False):
    return {"key": key, "pnl_pct": pnl, "trades": n, "lost": lost, "won": won, "pos": pos, "last": last, "is_account": acct}


def held(side, entry=100.0, last=110.0, since="10:00:00", mins=5.0):
    return {"side": side, "since": since, "entry": entry, "last": last, "held_min": mins}


CE = {"side": "CE", "book": "ts_c20_9y"}
PE = {"side": "PE", "book": "apex_edge"}


def test_names_match_the_card():
    assert L.NAMES == stat.BOOKS


def test_ranking_open_profit_ties_and_untraded_last():
    books = [row("a", 10.0, 2, 1, 1),
             row("b", 4.0, 1, 0, 1, pos=held("CE", 100, 112)),           # 4 + 12 = 16
             row("c", 16.0, 3, 2, 1),                                    # ties b; more losers
             row("d", -5.0, 1, 1, 0),
             row("e"),                                                   # never traded: after d even though 0 > -5
             row("ts_c20_9y", 30.0, 2, 0, 2, acct=True)]
    v = L.top_books(books, CE, n=6)
    # 13 Dec (owner: "other books ... who have won more on that day"): the book that gave the trade is not one of
    # the books shown; it is reported apart, with its own place in the day
    assert [b["key"] for b in v["books"]] == ["b", "c", "a", "d", "e"]
    assert [b["rank"] for b in v["books"]] == [2, 3, 4, 5, 6]
    assert v["counted"] == 6 and v["traded"] == 5 and v["scope"] == "all books"
    b = v["books"][0]
    assert b["day_pnl_pct"] == 16.0 and b["open_pnl_pct"] == 12.0 and b["trades"] == 1
    top = v["own"]
    assert top["name"] == book_names.name("ts_c20_9y") and top["is_account"] and top["is_source"] and top["family"] == "Leader" and top["rank"] == 1
    assert not v["books"][0]["is_account"] and not v["books"][0]["is_source"]
    assert L.top_books(books, {"side": "CE"})["own"] is None and L.top_books(books, {"side": "CE"})["books"][0]["key"] == "ts_c20_9y"
    v3 = L.top_books(books, CE)
    assert v3["n"] == 3 and len(v3["books"]) == 3
    assert L.top_books(books, CE, n=1)["books"][0]["key"] == "b"
    # ties with equal losers fall to the name
    assert [b["key"] for b in L.top_books([row("z", 5, 1, 0, 1), row("y", 5, 1, 0, 1)], CE)["books"]] == ["y", "z"]


def test_stance_both_ways():
    books = [row("a", 9, 1, 0, 1, pos=held("CE")), row("b", 8, 1, 0, 1, pos=held("PE", since="10:30:00", mins=2.26)),
             row("c", 7, 1, 0, 1, last={"side": "PE", "pnl_pct": 7.0, "t_out": "09:50:00"})]
    v = L.top_books(books, CE)
    assert [(b["stance"], b["side"]) for b in v["books"]] == [("with", "CE"), ("against", "PE"), ("flat", None)]
    assert "1 with the account's trade, 1 against, 1 flat" in v["note"]
    assert v["books"][1]["since"] == "10:30:00" and v["books"][1]["held_min"] == 2.3
    f = v["books"][2]
    assert f["since"] == "09:50:00" and f["held_min"] is None and f["open_pnl_pct"] is None
    assert f["last"] == {"side": "PE", "pnl_pct": 7.0, "t_out": "09:50:00"}
    v = L.top_books(books, PE)
    assert [b["stance"] for b in v["books"]] == ["against", "with", "flat"]
    v = L.top_books(books, {"side": "put"})                              # spelled out is read too
    assert [b["stance"] for b in v["books"]] == ["against", "with", "flat"]
    v = L.top_books(books, {})                                           # no side: nothing can be with or against
    assert [b["stance"] for b in v["books"]] == ["flat", "flat", "flat"] and "no side" in v["note"]
    # held time from t_in when the row gives no minutes
    v = L.top_books([row("a", pos={"side": "CE", "t_in": 1000.0, "entry": 50, "last": 45})], {"side": "CE", "now_s": 1300.0})
    assert v["books"][0]["held_min"] == 5.0 and v["books"][0]["open_pnl_pct"] == -10.0 and v["books"][0]["day_pnl_pct"] == -10.0


def test_fewer_than_three_traded_is_said():
    v = L.top_books([row("a", 3, 1, 0, 1), row("b"), row("c"), row("d")], CE)
    assert [b["key"] for b in v["books"]] == ["a", "b", "c"] and v["traded"] == 1
    assert v["note"].startswith("Only 1 of the 4 books has traded today")
    v = L.top_books([row("a"), row("b")], CE)
    assert v["traded"] == 0 and "None of the 2 books has traded today" in v["note"] and len(v["books"]) == 2
    v = L.top_books([], CE)
    assert v["books"] == [] and v["counted"] == 0 and v["note"] == "No books to rank yet."


def test_leader_family_only():
    books = [row("apex_edge", 50, 1, 0, 1), row("c20_9y", 5, 1, 0, 1), row("ts_c20_9y", 9, 1, 0, 1), row("pgb_c20_9y"),
             row("c20_8x", 99, 1, 0, 1)]
    v = L.top_books(books, CE, family="leader")
    assert v["scope"] == "Leader family" and v["counted"] == 3
    assert [b["key"] for b in v["books"]] == ["c20_9y", "pgb_c20_9y"] and v["own"]["key"] == "ts_c20_9y"
    assert "Leader-family books" in v["note"]
    v = L.top_books(books[1:4], CE)                                      # all books, but the top are all one family
    assert "All are Leader-family books" in v["note"]


def test_bad_input_never_raises():
    for books in (None, 5, "x", [None, 3, {}, {"nokey": 1}], {"a": None}, [{"key": None}]):
        for trade in (None, 7, {}, {"side": None}, {"side": 3.5}):
            v = L.top_books(books, trade)
            assert v["books"] == [] and isinstance(v["note"], str)
    nan = float("nan")
    junk = [{"key": "a", "pnl_pct": nan, "trades": "x", "lost": None, "won": -2, "pos": {"side": "CE", "entry": 0, "last": None},
             "last": "no"},
            {"key": "b", "pnl_pct": "7.5", "trades": 1.0, "pos": {"side": "??"}, "last": {"pnl_pct": nan}},
            {"key": 3, "pos": 4, "last": {}}]
    v = L.top_books(junk, {"side": "CE"}, n="3")
    assert len(v["books"]) == 3
    a = next(b for b in v["books"] if b["key"] == "a")
    assert a["day_pnl_pct"] == 0.0 and a["trades"] == 0 and a["stance"] == "with" and a["open_pnl_pct"] is None
    b = next(b for b in v["books"] if b["key"] == "b")
    assert b["day_pnl_pct"] == 7.5 and b["stance"] == "flat" and b["last"]["pnl_pct"] is None
    assert L.top_books(junk, CE, n=None)["n"] == 3 and L.top_books(junk, CE, n=-1)["books"] == []
    assert L.top_books({"a": {"pnl_pct": 1, "trades": 1}}, CE)["books"][0]["key"] == "a"     # {key: row} is read too


class Book:                                    # shaped like apex/engine/paper.py Book: .pos, .trades
    def __init__(self, pos=None, trades=()):
        self.pos, self.trades = pos, list(trades)


class Eng:
    day = "2026-12-14"
    champion = "conductor"

    def __init__(self, books):
        self.books = books


def tr(rr, ret, t_out="10:00:00"):
    return {"rr": rr, "ret_pct": ret, "time_in": "09:40:00", "time_out": t_out, "t_in": 100.0, "t_out": 200.0, "pnl_pts": ret}


def pos(rr, entry=100.0, last=None, t_in=1000.0, time_in="10:20:00"):
    p = {"rr": rr, "entry": entry, "t_in": t_in, "time_in": time_in, "strike": 26000.0, "key": "N"}
    if last is not None:
        p["last"] = last
    return p


def test_adapter_on_an_engine_shaped_object():
    eng = Eng({"conductor": Book(dict(pos("CE"), src="ts_c20_9y"), [tr("PE", 50.0)]),
               "conductor_rg": Book(None, [tr("CE", 500.0)]),             # another account: not a book of its own
               "RAW": Book(None, [tr("CE", 400.0)]), "random_entry": Book(None, [tr("CE", 300.0)]),
               "ts_c20_9y": Book(pos("CE", 100.0, 108.0), [tr("PE", -10.0, "09:50:00"), tr("CE", 20.0)]),
               "fade20": Book(pos("PE", 50.0), [tr("CE", 15.0)]),         # no last price yet: counted at entry
               "spot_orb45": Book(None, [tr("CE", 12.5, "10:05:00")]),
               "noise_brk": Book(), "broken": object(), "none_trades": Book()})
    eng.books["none_trades"].trades = None
    cache = {}
    rows = L.from_engine(eng, now_s=1300.0, cache=cache)
    assert sorted(r["key"] for r in rows) == ["broken", "fade20", "noise_brk", "none_trades", "spot_orb45", "ts_c20_9y"]
    v = L.top_books(rows, {"side": "CE", "book": "ts_c20_9y"})
    a, (b, c) = v["own"], v["books"][:2]
    assert (a["key"], a["name"], a["day_pnl_pct"], a["trades"], a["lost"], a["won"]) == ("ts_c20_9y", book_names.name("ts_c20_9y"), 18.0, 2, 1, 1)
    assert (a["stance"], a["side"], a["since"], a["held_min"], a["open_pnl_pct"]) == ("with", "CE", "10:20:00", 5.0, 8.0)
    assert a["last"] == {"side": "CE", "pnl_pct": 20.0, "t_out": "10:00:00"} and a["is_account"] and a["is_source"]
    assert (b["key"], b["stance"], b["open_pnl_pct"], b["day_pnl_pct"], b["is_account"]) == ("fade20", "against", 0.0, 15.0, False)
    assert (c["key"], c["name"], c["stance"], c["since"], c["is_account"]) == ("spot_orb45", book_names.name("spot_orb45"), "flat", "10:05:00", True)
    assert v["counted"] == 6 and v["traded"] == 3
    # the kept sums are refreshed when a trade is added, and a call without a clock or a cache still works
    eng.books["spot_orb45"].trades.append(tr("PE", 30.0, "10:40:00"))
    v = L.top_books(L.from_engine(eng, now_s=1300.0, cache=cache), {"side": "CE"})
    assert v["books"][0]["key"] == "spot_orb45" and v["books"][0]["day_pnl_pct"] == 42.5
    assert v["books"][0]["last"]["t_out"] == "10:40:00"
    v = L.top_books(L.from_engine(eng), {"side": "CE"})
    assert v["books"][1]["key"] == "ts_c20_9y" and v["books"][1]["held_min"] is None
    assert L.from_engine(None) == [] and L.from_engine(object()) == [] and L.from_engine(Eng(None)) == []
    v = L.top_books(L.from_engine(Eng({"a": None, "b": 5})), CE)          # things that are not books: flat, untraded
    assert [b["key"] for b in v["books"]] == ["a", "b"] and v["traded"] == 0


def test_speed_130_books():
    books = {"conductor": Book(pos("CE"), [tr("CE", 1.0)])}
    for i in range(130):
        books["bk_%03d" % i] = Book(pos("CE" if i % 2 else "PE", 100.0, 100.0 + i % 7) if i % 3 == 0 else None,
                                    [tr("CE", (j * 7 + i) % 23 - 9.0) for j in range(i % 14)])
    eng, cache = Eng(books), {}
    L.top_books(L.from_engine(eng, 1300.0, cache), CE)                   # the first call fills the kept sums
    best = cal = 1e9
    for _ in range(100):
        t0 = time.perf_counter()
        v = L.top_books(L.from_engine(eng, 1300.0, cache), CE)
        best = min(best, time.perf_counter() - t0)
    for _ in range(10):                                                  # how slow is this machine right now?
        t0 = time.perf_counter()
        s = 0
        for i in range(100000):
            s += i
        cal = min(cal, time.perf_counter() - t0)
    assert len(v["books"]) == 3 and v["counted"] == 130
    # under 1 ms on a machine that adds 100,000 numbers in 4 ms or less (an idle laptop takes about 2.5); when other
    # jobs are starving the machine (13 Dec: the same loop took 33 ms beside a replay) the bound stretches with it
    bound = 0.001 * max(1.0, cal / 0.004)
    assert best < bound, "adapter + ranking took %.3f ms for 130 books (bound %.3f ms)" % (best * 1e3, bound * 1e3)
