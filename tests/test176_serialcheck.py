"""Compare complete, ordered account snapshots with the ordinary encoder."""
import json
import math

import pytest

from apex.engine import paper


DAY = "2026-12-22"


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    for key in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, key, {"day": None, "m": {}})
    monkeypatch.setattr(paper, "_CACHE_AUDIT", {"ptr": 0, "checked": 0, "stale": 0, "last": ""})


def reference(books):
    states = {name: b.to_json() for name, b in books.items()}
    for state in states.values():
        state["trades"] = state.pop("trades")
    return json.dumps(states, default=str)


def test_four_accounts_shared_observations_independent_handoffs(monkeypatch):
    names = ("conductor", "trial_summit", "trial_plan_pressure", "trial_entry")
    trigger = {f"f{i}": i / 100 for i in range(128)}
    trigger.update({'prefix, "q': 0, "q": 0, "\U0001f300": 0, "\ud83c\udf00": 0, "last": None})
    books = {name: paper.Book(name, {"chase": True}, DAY) for name in names}
    jobs, snapshots = [], []
    monkeypatch.setattr(paper.config, "REPLAY_FAST", False)
    monkeypatch.setattr(paper._SAVER, "put", lambda path, parts: jobs.append(parts))
    for i, b in enumerate(books.values()):
        b.pos = {"last": 1.0, "weather_trig": trigger.copy(), "weather_hold": [{"n": 1}, {"n": 2}]}
        if i % 2:
            b.pos = dict(reversed(b.pos.items()))
        b.ctl["owner"] = {"pending": ["A", i]}
        b.trades = [paper.ClosedTrade(exit=10, t_out=k, key=b.name, fill={"qty": 65}) for k in range(4)]

    def capture():
        snapshots.append(reference(books))
        paper.save_books_async(books, DAY)

    capture()
    for value in (math.nextafter(0., 1.), -0., 0., 1., 1, True, False, math.inf,
                  -math.inf, math.nan, None, '"last": null', 1.0):
        for j, b in enumerate(books.values()):
            b.pos["last"] = value
            if j in (0, 3):
                for key in ("q", "f9", "f31", "f47", "f68", "f112"):
                    b.pos["weather_trig"][key] = value
            if j == 1:
                b.pos["weather_trig"]["\ud83c\udf00"] = value
                b.ctl["owner"]["pending"][0] = value
            if j == 2:
                b.pos["weather_hold"][1]["last"] = value
        capture()
        capture()

    for b in books.values():
        b.trades.append(paper.ClosedTrade(b.pos, exit=25., t_out=120))
        b.pos = None
        capture()
        b.trades[-1]["weather_trig"]["f112"] = -0.
        paper.touch(b.trades[-1])
        b.pos = {"last": 7., "weather_trig": trigger.copy()}
        capture()

    for b in books.values():
        b.trades[0]["fill"]["qty"] += 1   # unannounced historical edits require audit
    assert paper._books_text(books, DAY, full=True) == reference(books)
    assert paper._CACHE_AUDIT["stale"] == len(books)
    assert not paper._BOOK_PHOTOS["m"]
    capture()
    assert all(type(piece) is str for parts in jobs for piece in parts)
    assert ["".join(parts) for parts in jobs] == snapshots


@pytest.mark.parametrize("width", [63, 64, 99, 100, 256])
def test_colliding_markers_during_warm_sparse_edits(width):
    b = paper.Book("trial_entry", {}, DAY)
    books = {b.name: b}
    photo = {str(i): i for i in range(width - 3)}
    photo.update(last=None, weather_trig=None, weather_hold=None)
    b.pos = {"last": 0., "weather_trig": photo, "weather_hold": [{"n": 2}, {"n": 1}],
             "comment": '", "last": null, "weather_hold": null'}
    saved = []
    for j in range(9):
        b.pos["last"] = (-1.) ** j * math.ldexp(1., -1074 + j)
        for key in ("1", "3", "5", "9", "21", "55"):
            photo[key] = b.pos["last"]
        saved.append((paper._books_chunks(books, DAY), reference(books)))
    # Introduce an ambiguous marker beside the trigger, then remove it.
    for field in ("last", "weather_trig", "weather_hold"):
        b.pos["weather_hold"][0][field] = None
        for _ in range(2):
            b.pos["last"] += 1.
            saved.append((paper._books_chunks(books, DAY), reference(books)))
        del b.pos["weather_hold"][0][field]
    assert all("".join(parts) == expected for parts, expected in saved)
