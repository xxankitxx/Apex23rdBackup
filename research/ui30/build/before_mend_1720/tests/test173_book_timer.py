"""The book lap includes preemption before any book starts. No individual book owns that pause."""
from datetime import datetime
from types import SimpleNamespace as NS

import pytest

from apex import engine_main as em


@pytest.mark.parametrize("names", [(), ("a",), ("a", "b", "c")])
def test_book_timer_does_not_inherit_last_tick_label(monkeypatch, names):
    e = em.Engine.__new__(em.Engine)
    e.missed = e.conductor = None
    e._photo_checked = True
    e._exit_signature = lambda: ()
    e._exit_sig = ()
    e._tape_decision = lambda ctx: None
    now = datetime(2026, 12, 22, 10)
    clock = NS(t=1.)
    monkeypatch.setattr(em, "time", NS(perf_counter=lambda: clock.t))
    monkeypatch.setattr(em.paper, "entry_clock", lambda *_: None)

    class InterruptedBooks(dict):
        def items(self):
            clock.t += .050
            for name, book in super().items():
                yield name, book
                clock.t += .004

    def run(books):
        e.books = books
        e._ph = {"step:pre-books": .005}
        e._lap_t = clock.t
        e.run_books(dict(now_s=1., now_dt=now))
        e._lap("books")

    book = NS(p={"conductor": True})
    run({"previous": book})
    run(InterruptedBooks.fromkeys(names, book))
    stats = em._PhaseCalls()
    stats.add(e._ph, now, 80.)
    row = stats.report()["run_books"]
    assert row["max_ms"] == 50 + 4 * len(names)
    assert "book:previous" not in e._ph
    for name in names:
        assert e._ph["book:" + name] == pytest.approx(.004)
    assert row["worst"]["top_ms"] == (4. if names else 0.)
