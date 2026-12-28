"""Generated snapshots only. Compare complete text, including key order and types."""
import json

import pytest

from apex.engine import paper


DAY = "2026-12-20"


@pytest.fixture(autouse=True)
def _isolate(monkeypatch):
    for key in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, key, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})


def _expected(books):
    result = {}
    for k, b in books.items():
        row = b.to_json()
        row["trades"] = row.pop("trades")
        result[k] = row
    return json.dumps(result, default=str)


def _position():
    return {"key": "opt", "last": 10.0, "weather_trig": {str(i): i / 5 for i in range(128)},
            "weather_hold": [{"mark": i, "p": 1.25, "why": "₹"} for i in range(3)]}


def _book():
    b = paper.Book("b", {}, DAY)
    b.pos = _position()
    b.trades = [paper.ClosedTrade(_position(), exit=20.5, t_out=i) for i in range(6)]
    return b


def test_open_and_latest_mutations_are_frozen(monkeypatch):
    b = _book()
    books = {"b": b}
    got, expected = [], []
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    monkeypatch.setattr(paper._SAVER, "put", lambda path, pieces: got.append(pieces))
    for i, value in enumerate((1, True, 1.0, 0.0, -0.0, False, "₹", '"a": null', None,
                               float("nan"), float("inf"), float("-inf"), [5], {"x": 4})):
        for pos in (b.pos, b.trades[-1]):
            pos["last"] += .01
            trig = pos["weather_trig"]
            trig["64"] = value
            pos["weather_hold"][1]["p"] = value
            if i == 3:
                trig["0"] = trig.pop("0")
            if i == 7:
                pos["extra"] = {"weather_hold": None, "weather_trig": None}
            if i == 8:
                pos.pop("extra")
        b.trades[-1]["exit"] += .5
        expected.append(_expected(books))
        paper.save_books_async(books, DAY)
    b.pos["weather_trig"]["64"]["x"] = -1
    b.trades[-1]["weather_hold"].clear()
    assert ["".join(row) for row in got] == expected
    assert all(type(piece) is str for row in got for piece in row)


def test_distinct_keys_that_encode_alike():
    b = _book()
    p = b.pos["weather_trig"]
    p["\U0001f300"] = p["\ud83c\udf00"] = "one"
    books = {"b": b}
    assert paper._books_text(books, DAY) == _expected(books)
    p["\ud83c\udf00"] = '"two"'
    assert paper._books_text(books, DAY) == _expected(books)


def test_moving_to_closed_revisions_and_audits():
    b = _book()
    books = {"b": b}
    assert paper._books_text(books, DAY) == _expected(books)
    t = paper.ClosedTrade(b.pos, exit=50.0, t_out=10)
    b.trades.append(t)
    b.pos = None
    assert paper._books_text(books, DAY) == _expected(books)
    t["exit"] = 49.5
    assert paper._books_text(books, DAY) == _expected(books)
    t["weather_hold"][0]["p"] = -0.0  # next rolling audit includes this trade
    assert paper._books_text(books, DAY) == _expected(books)
    assert paper._CACHE_AUDIT["stale"] == 1
    t["weather_trig"]["120"] = ["replaced"]
    paper.touch(t)
    assert paper._books_text(books, DAY) == _expected(books)
    t["weather_trig"]["120"].append("full repair")
    assert paper._books_text(books, DAY, full=True) == _expected(books)
    assert paper._CACHE_AUDIT["stale"] == 2
    assert paper._books_text(books, DAY) == _expected(books)
    assert paper._books_text({}, "2026-12-21") == "{}"
    assert not paper._BOOK_PHOTOS["m"]


def test_shared_fields_and_cache_size():
    b = _book()
    books = {"b": b}
    for i in range(30):
        b.trades.append(paper.ClosedTrade(b.pos, exit=i, t_out=i))
        assert paper._books_text(books, DAY) == _expected(books)
    assert len(paper._BOOK_PHOTOS["m"]) <= 2
    b.pos["weather_hold"][0]["p"] = "different"
    for t in b.trades[6:]:
        paper.touch(t)
    assert paper._books_text(books, DAY) == _expected(books)


def test_nested_and_custom_values_are_live():
    class Sensor:
        value = "first"

        def __str__(self):
            return self.value

    b = _book()
    books = {"b": b}
    sensor = Sensor()
    b.pos["weather_hold"][0]["p"] = sensor
    b.trades[-1]["weather_trig"]["64"] = sensor
    assert paper._books_text(books, DAY) == _expected(books)
    sensor.value = "second"
    paper.touch(b.trades[-1])
    assert paper._books_text(books, DAY) == _expected(books)
    b.trades[-1]["weather_hold"].append(b.trades[-1])
    paper.touch(b.trades[-1])
    with pytest.raises(ValueError, match="Circular"):
        paper._books_chunks(books, DAY)

