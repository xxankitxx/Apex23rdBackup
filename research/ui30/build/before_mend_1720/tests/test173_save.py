"""Byte ordering, snapshot isolation and audit invariants on generated books."""
import json

import pytest

from apex import config
from apex.engine import paper


DAY = '2026-12-20'


def _reference(books):
    # The file has historically placed trades last, unlike Book.to_json().
    obj = {}
    for name, book in books.items():
        j = book.to_json()
        j["trades"] = j.pop("trades")
        obj[name] = j
    return json.dumps(obj, default=str)


def _books():
    books = {}
    for i in range(3):
        name = f'book "₹" {i}'
        b = books[name] = paper.Book(name, {"rule": ("R", i)}, DAY)
        b.pos = {"price": 1.25, "weather_trig": {str(k): k * 0.5 for k in range(400)},
                 "weather_hold": [{"last": 3.0}], "why": 'quoted "weather_trig": null'}
        b.trades = [paper.ClosedTrade({"key": name, "exit": 112, "t_out": j, "x": [j]}) for j in range(7)]
    return books


@pytest.fixture(autouse=True)
def _isolate(monkeypatch):
    for name in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, name, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})


def test_saved_chunks_frozen_and_byte_exact(monkeypatch):
    jobs = []
    monkeypatch.setattr(config, "REPLAY_FAST", False)
    monkeypatch.setattr(paper._SAVER, "put", lambda path, chunks: jobs.append(chunks))
    books = _books()
    b = next(iter(books.values()))
    photo = b.pos["weather_trig"]
    expected = []
    for index, value in enumerate((0.0, -0.0, 0, 1, True, 1.0, "₹", [8.0])):
        b.pos["price"] += 1.5
        b.pos["weather_hold"][0]["last"] = index
        b.trades[4]["exit"] += 1
        photo["0"] = value
        if index == 3:
            photo["1"] = photo.pop("1")
        if index == 5:
            b.pos["extra"] = {"weather_trig": None}
        for _ in range(2):
            expected.append(_reference(books))
            paper.save_books_async(books, DAY)
    photo["0"][0] += 1
    expected.append(_reference(books))
    paper.save_books_async(books, DAY)
    b.pos = None
    b.trades.append(paper.ClosedTrade(exit=12.5, t_out=456))
    expected.append(_reference(books))
    paper.save_books_async(books, DAY)
    assert ["".join(parts) for parts in jobs] == expected
    assert all(type(p) is str for parts in jobs for p in parts)
    assert all(any(p is paper._TRADE_JSON["m"][id(t)][3] for p in jobs[-1]) for t in b.trades)
    assert paper._books_text({}, "2026-12-21") == "{}"
    assert not paper._BOOK_PHOTOS["m"]


def test_rolling_audit_and_full_save_are_uncached():
    books = _books()
    b = next(iter(books.values()))
    assert paper._books_text(books, DAY) == _reference(books)
    assert paper._CACHE_AUDIT["ptr"] == 2
    b.trades[2]["x"][0] = "unannounced"
    assert paper._books_text(books, DAY) == _reference(books)
    assert paper._CACHE_AUDIT["stale"] == 1
    b.trades[6]["x"][0] = "announced"
    paper.touch(b.trades[6])
    assert paper._books_text(books, DAY) == _reference(books)
    b.trades[0]["x"].append(42)
    assert paper._books_text(books, DAY, full=True) == _reference(books)
    assert paper._CACHE_AUDIT["stale"] == 2
    assert paper._CACHE_AUDIT["checked"] == 3 * 2 + 21


def test_encoder_failure_precedes_handoff(monkeypatch):
    books = _books()
    b = next(iter(books.values()))
    paper._books_chunks(books, DAY)
    monkeypatch.setattr(config, "REPLAY_FAST", False)
    monkeypatch.setattr(paper._SAVER, "put", lambda *a: pytest.fail("incomplete handoff"))
    b.pos["weather_trig"]["loop"] = b.pos
    with pytest.raises(ValueError, match="Circular reference"):
        paper.save_books_async(books, DAY)


def test_sync_generation_roundtrip_and_durability(tmp_path, monkeypatch):
    saver = paper._Saver()
    monkeypatch.setattr(paper, "_SAVER", saver)
    monkeypatch.setattr(config, "PAPER_DIR", str(tmp_path))
    monkeypatch.setattr(config, "REPLAY_FAST", False)
    syncs = []
    real_fsync = paper.os.fsync

    def record_sync(fd):
        syncs.append(fd)
        real_fsync(fd)

    monkeypatch.setattr(paper.os, "fsync", record_sync)
    books = _books()
    path = tmp_path / f"{DAY}.json"
    old_chunks = paper._books_chunks(books, DAY)
    old_gen = saver.supersede(str(path))
    b = next(iter(books.values()))
    b.pos["weather_hold"].append({"last": 2})
    b.trades[-1]["exit"] = 101
    assert paper.save_books(books, DAY)
    assert saver.on_disk[str(path)] > old_gen
    assert saver.commit(old_gen, str(path), old_chunks, ".tmp")
    assert len(syncs) == 1
    assert path.read_bytes() == _reference(books).encode("utf-8")
    assert list(tmp_path.iterdir()) == [path]
