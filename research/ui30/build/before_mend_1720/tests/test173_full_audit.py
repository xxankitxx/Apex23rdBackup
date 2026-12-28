"""Audit repairs must survive later ordinary saves."""
import json
from apex.engine import paper

def test_full_audit_survives_ordinary_save(monkeypatch):
    for name in ("_TRADE_JSON", "_BOOK_TRADES_CACHE", "_BOOK_HEAD_CACHE", "_BOOK_PHOTOS"):
        monkeypatch.setattr(paper, name, {"day": None, "m": {}})
    audit = {"ptr": 0, "checked": 0, "stale": 0, "last": ""}
    monkeypatch.setattr(paper, "_CACHE_AUDIT", audit)
    monkeypatch.setattr(paper, "AUDIT_PER_SAVE", 2)
    day = "2026-12-21"
    books = {str(i): paper.Book(str(i), {"setting": 1}, day) for i in range(5)}
    for b in books.values():
        b.trades = [paper.ClosedTrade(exit=1, t_out=9, weather_trig={"nested": [1]})]
    paper._books_text(books, day)
    books["2"].trades[0]["weather_trig"]["nested"][0] = 2
    books["2"].p["setting"] = 2
    repaired = paper._books_text(books, day, full=True)
    assert audit["stale"] == 1 and audit["ptr"] == 4
    assert json.loads(repaired)["2"] == books["2"].to_json()
    assert paper._books_text(books, day) == repaired


def test_flat_book_scalar_json_types_are_preserved():
    day = "2026-12-21"
    b = paper.Book("b", {}, day)
    for value in [1, True, 1.0, 0.0, -0.0, False]:
        b.ctl["pb_done"] = value
        expected = b.to_json()
        expected["trades"] = expected.pop("trades")  # same order as the cached file
        assert paper._books_text({"b": b}, day) == json.dumps({"b": expected}, default=str)
