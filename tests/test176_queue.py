"""Queue accuracy for delayed, superseded, failed and repeated account captures."""
import json
import sys
import threading

import pytest

from apex.engine import paper


DAY = "2026-12-22"


@pytest.fixture
def queue(monkeypatch, tmp_path):
    for key in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, key, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})
    monkeypatch.setattr(paper.config, "PAPER_DIR", str(tmp_path))
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    jobs = []
    monkeypatch.setattr(paper._SAVER, "put", lambda path, pieces: jobs.append(pieces))
    return jobs


def sample():
    obs = {f"f{i}": i / 10 for i in range(160)}
    obs.update({"nonfinite": float("inf"), "huge": 2**100, "neg": -0.0,
                "bool": True, "missing": None, "quote": '"', "a\u1234": "\u2028", "null": "null"})
    books = {}
    for i in range(3):
        b = paper.Book(str(i), {}, DAY)
        books[b.name] = b
        b.pos = {"last": 89.0, "weather_trig": obs.copy(), "weather_hold": [{"a": 0.0}, {"b": 1}]}
    return books


def raw(books):
    data = {k: v.to_json() for k, v in books.items()}
    for row in data.values():
        row["trades"] = row.pop("trades")
    return json.dumps(data, default=str)


def test_pending_photo_snapshot_mutation_close_reset_and_repeat(queue):
    books = sample()
    expected = []

    def save():
        expected.append(raw(books))
        paper.save_books_async(books, DAY)

    save()
    assert isinstance(queue[0], paper._SaveChunks)
    p = [r for r in queue[0].parts if isinstance(r, paper._QueuedPhoto)]
    assert len(p) == 3 and p[0] is p[1] and p[0].text is None
    t = books["0"].pos["weather_trig"]
    t["f13"] = -0.0
    t["f77"] = 0
    books["1"].pos["last"] = -0.0
    save()
    assert p[0].text is None
    assert paper._books_text(books, DAY) == raw(books)
    t["f3"] = {"live": [1]}
    save()
    t["f3"]["live"].append(2)
    b = books["1"]
    b.trades.append(paper.ClosedTrade(b.pos, exit=100, t_out=5))
    b.pos = None
    save()
    assert paper._books_text(books, DAY, full=True) == raw(books)
    books.clear()
    for j in [2, 3, 0, 1, 1, 0]:
        assert "".join(queue[j]) == expected[j]


def test_queued_render_failure_mid_write_retries_identical_file(queue, monkeypatch, tmp_path):
    books = sample()
    books["2"].pos["weather_trig"]["f8"] = 123
    want = raw(books)
    paper.save_books_async(books, DAY)
    books.clear()
    original = paper._QueuedPhoto.render
    calls = []

    def transient(obj):
        calls.append(obj)
        if len(calls) == 3:
            raise OSError("injected mid-write")
        return original(obj)

    monkeypatch.setattr(paper._QueuedPhoto, "render", transient)
    target = str(tmp_path / "fixture.json")
    with pytest.raises(OSError, match="mid-write"):
        paper._write_tmp(target, queue[0])
    paper._write_tmp(target, queue[0])
    assert (tmp_path / "fixture.json.tmp").read_text("utf8") == want
    assert "".join(queue[0]) == want


def test_huge_integer_raises_before_handoff(queue):
    cap = sys.get_int_max_str_digits()
    if not cap:
        pytest.skip("unlimited conversion")
    books = sample()
    books["2"].pos["weather_trig"]["f80"] = 10**cap
    with pytest.raises(ValueError):
        paper.save_books_async(books, DAY)
    assert not queue


def test_consumer_blocked_does_not_hold_new_capture_or_touch_book(queue, monkeypatch):
    books = sample()
    want = raw(books)
    paper.save_books_async(books, DAY)
    started, release = threading.Event(), threading.Event()
    result = []
    original = paper._QueuedPhoto.render

    def wait_for_writer(obj):
        if threading.current_thread() is th:
            started.set()
            assert release.wait(10)
        return original(obj)

    monkeypatch.setattr(paper._QueuedPhoto, "render", wait_for_writer)
    th = threading.Thread(target=lambda: result.append("".join(queue[0])))
    th.start()
    try:
        assert started.wait(10)
        for book in books.values():
            book.pos["weather_trig"]["f18"] = None
            book.pos["last"] = 101.25
        paper.save_books_async(books, DAY)
        assert "".join(queue[-1]) == raw(books)
        assert th.is_alive()
    finally:
        release.set()
        th.join(10)
    assert not th.is_alive() and result == [want]
