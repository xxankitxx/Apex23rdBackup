"""Generated observations for open-book serialization. Compare complete JSON in historical field order."""
import json
from types import SimpleNamespace

import pytest

from apex.engine import paper


DAY = "2026-12-22"


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    for key in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, key, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})


def expected(books):
    rows = {name: b.to_json() for name, b in books.items()}
    for row in rows.values():
        row["trades"] = row.pop("trades")
    return json.dumps(rows, default=str)


def portfolio():
    photo = {f"f{i}": i / 2 for i in range(120)}
    holds = [{"bid": 41.5, "ask": 42.5}, {"mark": 100}]
    books = {}
    for i in range(6):
        name = f'b{i}"₹'
        book = books[name] = paper.Book(name, {"price": i + .5}, DAY)
        pos = {"weather_trig": photo.copy(), "weather_hold": [m.copy() for m in holds],
               "nested": {"value": [i]}, "key": name}
        book.pos = dict(reversed(pos.items())) if i % 2 else pos
    return books


def test_cold_copies_and_subsequent_mutations_are_independent(monkeypatch):
    books = portfolio()
    a, b, c, d, e, f = books.values()
    c.pos["weather_trig"].update(f0=-0.0, f119="new")
    d.pos["weather_trig"]["f5"] = d.pos["weather_trig"].pop("f5")
    e.pos["weather_hold"][0]["bid"] = ["nested"]
    f.pos["nested"]["weather_trig"] = None
    jobs, want = [], []
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    monkeypatch.setattr(paper._SAVER, "put", lambda path, pieces: jobs.append(pieces))
    for i in range(5):
        want.append(expected(books))
        paper.save_books_async(books, DAY)
        a.pos["weather_trig"].update(f0=i, f119=-i)
        b.pos["weather_hold"][0].update(bid=i, ask=i * 2)
        c.pos["nested"]["value"].append(i)
        e.pos["weather_hold"][0]["bid"].append(i)
    assert ["".join(chunks) for chunks in jobs] == want
    assert all(type(s) is str for chunks in jobs for s in chunks)
    assert paper._books_text(books, DAY, full=True) == expected(books)
    assert not paper._BOOK_PHOTOS["m"]


def test_two_changes_preserve_escaped_keys_and_ambiguous_unicode():
    photo = {'prefix, "q': 1, 'q': 1, 'x': '"q": 1', '': False,
             '\U0001f300': 'old', '\ud83c\udf00': 'old', 'f': None}
    cached = None
    for changes in ({}, {"q": -0., "x": ", \"q\": 0"}, {'prefix, "q': True, "": 1},
                    {"\ud83c\udf00": 2, "f": float("inf")}, {"q": "x", "\U0001f300": -2},
                    {"q": None, "x": 12.5, "f": True}):
        photo.update(changes)
        cached = paper._flat_photo(photo, cached)
        assert cached[2] == json.dumps(photo)


@pytest.mark.parametrize("hint", [0, 1, 2, 200])
def test_iterator_length_is_only_a_hint(monkeypatch, hint):
    photo = {"a": True, "b": 0, "c": 0.0, "d": 1}
    cached = paper._flat_photo(photo, None)
    monkeypatch.setattr(paper, "operator", SimpleNamespace(is_=paper.operator.is_, length_hint=lambda _: hint))
    photo.update(a=1, d=1.0)
    assert paper._flat_photo(photo, cached)[2] == json.dumps(photo)
    photo["b"] = -0.0
    assert paper._flat_photo(photo, cached)[2] == json.dumps(photo)


def test_failed_capture_does_not_submit_an_incomplete_snapshot(monkeypatch):
    books = portfolio()
    b = list(books.values())[-1]
    old = paper._books_chunks(books, DAY)
    before = expected(books)
    b.pos["weather_trig"].update(f0=42, f99=b.pos)
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    monkeypatch.setattr(paper._SAVER, "put", lambda *args: pytest.fail("unexpected handoff"))
    with pytest.raises(ValueError, match="Circular"):
        paper.save_books_async(books, DAY)
    b.pos["weather_trig"]["f99"] = False
    assert paper._books_text(books, DAY) == expected(books)
    assert "".join(old) == before



def test_empty_restored_positions_do_not_alias_flat_headers():
    b = paper.Book("synthetic", {"rule": "test"}, DAY)
    books = {b.name: b}
    for pos in (None, {}, None, [], {}, None):
        b.pos = pos
        assert "".join(paper._books_chunks(books, DAY)) == expected(books)
