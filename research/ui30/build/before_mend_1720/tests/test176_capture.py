"""Warm open-book capture must keep full JSON order, bytes and frame isolation."""
import json

import pytest

from apex.engine import paper


DAY = "2026-12-22"


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    for key in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, key, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})


def _book():
    b = paper.Book("quoted \"name\"", {"v": [1, {"x": 1.0}]}, DAY)
    b.fired_episodes = {1, 3}
    b.ctl["owner"] = {"id": 1, "owner": "pending"}
    b.pos = {"last": 1.25, "weather_trig": {str(i): i / 3 for i in range(100)},
             "signal": {"z": 1.25, "x": 0}, "conviction": ({"chips": [1, 2]},),
             "weather_hold": [{"mark": 1}, {"mark": 2}]}
    return b


def _expected(b):
    obj = b.to_json()
    obj["trades"] = obj.pop("trades")
    return json.dumps({b.name: obj}, default=str)


@pytest.mark.parametrize("reverse", [False, True])
def test_nested_edits_never_rewrite_an_earlier_frame(reverse):
    b = _book()
    if reverse:
        b.pos = dict(reversed(b.pos.items()))
    old = []
    for i, value in enumerate((False, 0, 0.0, -0.0, 1.0, 1, True, "₹", None, float("nan"), [1, 2])):
        b.pos["last"] = value
        b.pos["weather_trig"]["99"] = i
        b.pos["conviction"][0]["chips"][1] = value
        b.p["v"][1]["x"] = value
        b.ctl["owner"]["owner"] = value
        b.fired_episodes = {i, i + 1}
        signal = b.pos["signal"]
        key = next(iter(signal))
        signal[key] = signal.pop(key)
        for _ in range(3):
            old.append((paper._books_chunks({b.name: b}, DAY), _expected(b)))
    b.pos["conviction"][0]["chips"][1].append(4)
    b.trades.append(paper.ClosedTrade(b.pos, exit=102, t_out=99))
    b.pos = None
    assert paper._books_text({b.name: b}, DAY) == _expected(b)
    assert all("".join(parts) == expected for parts, expected in old)
    assert all(type(s) is str for parts, _ in old for s in parts)


def test_each_nested_change_alone_invalidates_a_warm_header():
    b = _book()
    books = {b.name: b}
    for target, key, value in (
        (b.pos["signal"], "x", False), (b.pos["conviction"][0]["chips"], 1, 2.0),
        (b.ctl["owner"], "id", True), (b.p["v"][1], "x", 1),
        (b.pos["weather_hold"][0], "mark", 5), (b.pos["weather_trig"], "0", -0.0),
        (b.pos, "last", -0.0), (b.pos, "last", 0.0), (b.pos, "last", float("inf")),
        (b.pos, "last", None), (b.pos, "last", 1.25),
    ):
        for _ in range(2):
            assert paper._books_text(books, DAY) == _expected(b)
        target[key] = value
        assert paper._books_text(books, DAY) == _expected(b)
    for _ in range(2):
        assert paper._books_text(books, DAY) == _expected(b)
    b.fired_episodes = {1, 4}
    assert paper._books_text(books, DAY) == _expected(b)
    b.pos["signal"]["z"] = b.pos["signal"].pop("z")
    assert paper._books_text(books, DAY) == _expected(b)


@pytest.mark.parametrize("location", ["signal", "weather_hold", "weather_trig"])
def test_quote_marker_collision_and_recovery(location):
    b = _book()
    target = b.pos[location]
    if type(target) is list:
        target = target[0]
    target["last"] = None
    for i in range(7):
        b.pos["last"] = 1.25 + i
        if i == 3:
            target.pop("last")
        assert paper._books_text({b.name: b}, DAY) == _expected(b)


def test_unusual_values_depth_and_cycles():
    class Custom:
        text = "before"

        def __str__(self):
            return self.text

    b = _book()
    books = {b.name: b}
    sensor = Custom()
    for value in (sensor, {"level": [[[[[[[[[1]]]]]]]]]}, ["plain"]):
        b.pos["conviction"][0]["chips"][1] = value
        for i in range(4):
            sensor.text = str(i)
            b.pos["last"] += .5
            assert paper._books_text(books, DAY) == _expected(b)
    b.pos["conviction"][0]["chips"][1] = b.pos
    with pytest.raises(ValueError, match="Circular"):
        paper._books_chunks(books, DAY)
    b.pos["conviction"][0]["chips"][1] = True
    assert paper._books_text(books, DAY) == _expected(b)
