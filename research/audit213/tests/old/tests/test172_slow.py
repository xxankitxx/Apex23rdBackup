"""Synthetic publication checks. No table, worker or market inputs."""
from types import SimpleNamespace

import numpy as np
import pytest

from apex import engine_main as em, table
from apex.engine import paper


def point(t):
    return [t, 105.0, 55.25, 49.75, None]


@pytest.fixture
def sample(monkeypatch):
    engine = em.Engine.__new__(em.Engine)
    clock = SimpleNamespace(t=30.0)
    monkeypatch.setattr(em, "time", SimpleNamespace(monotonic=lambda: clock.t))
    engine.watch = em.StraddleWatch()
    engine.watch.series.extend(point(float(i)) for i in range(5))
    engine.ideas = SimpleNamespace(view=lambda: {"msg": "λ", "value": clock.t})
    engine._safe = lambda name, fn, default: fn()
    engine.books = {name: paper.Book(name, {}, "") for name in ("B", "A")}
    for b in engine.books.values():
        b.trades.extend(paper.ClosedTrade(pnl_pts=i, pnl_rs=i * 10) for i in range(50))
    return engine, clock


def reference(e):
    return {"straddle_watch": table.dumps_part(e.watch.view()),
            "ideas": table.dumps_part(e.ideas.view() if e.ideas else None),
            "variants": table.dumps_part(sorted([b.stats() for b in e.books.values()],
                                                key=lambda row: -row["pnl_rs"]))}


def test_one_second_refresh_and_current_watch(sample):
    e, clock = sample
    first = e._slow_parts()
    assert first == reference(e)
    old = e.books["A"]
    old.trades[4]["pnl_rs"] = 99999
    old.capital += 10
    old.pos = {"entry": 123.45}
    e.watch.px = 222.5
    expected = dict(first, straddle_watch=table.dumps_part(e.watch.view()))
    e.watch.series.append(point(6.0))
    clock.t += 0.999
    assert e._slow_parts() == expected
    clock.t = 31.0
    assert e._slow_parts() == reference(e)
    assert e._slow_parts()["variants"] != first["variants"]
    e.books["B"].trades.append({"pnl_pts": -1.0, "pnl_rs": -10.0})
    clock.t += 1
    assert e._slow_parts() == reference(e)
    e.books["B"].trades[-1]["pnl_rs"] = 222222
    clock.t += 1
    assert e._slow_parts() == reference(e)


def test_rolling_window_encodes_only_new_rows(sample, monkeypatch):
    e, clock = sample
    e._slow_parts()
    dumps = table.dumps_part
    calls = []

    def track(obj):
        if type(obj) is list and obj and type(obj[0]) is list:
            calls.append(len(obj))
        return dumps(obj)

    monkeypatch.setattr(table, "dumps_part", track)
    for drop, add in [(0, 0), (0, 2), (1, 1), (3, 2), (1, 0)]:
        for _ in range(drop):
            e.watch.series.popleft()
        clock.t += 1
        e.watch.series.extend(point(clock.t + i / 10) for i in range(add))
        assert e._slow_parts() == reference(e)
    assert calls == [2, 1, 2]


def test_in_place_edits_reset_and_exception_do_not_poison_cache(sample):
    e, clock = sample
    e.ideas = None
    e.books = {}
    e._slow_parts()
    rows = e.watch.series
    for x in [0.0, -0.0, 0, 0.0, float("nan"), float("-inf"), np.float32("nan"), [1]]:
        rows[2][1] = x
        clock.t += 1
        assert e._slow_parts() == reference(e)
    rows[2][1].append(2)
    clock.t += 1
    assert e._slow_parts() == reference(e)
    rows[2] = point(2.0)
    clock.t += 1
    assert e._slow_parts() == reference(e)
    rows[2] = [2.0, 4, 9]
    clock.t += 1
    assert e._slow_parts() == reference(e)
    e.watch = em.StraddleWatch()
    clock.t += 1
    assert e._slow_parts() == reference(e)
    e.watch.series.extend(point(float(i)) for i in range(5))
    clock.t += 1
    assert e._slow_parts() == reference(e)
    e.watch.series.append(point(8.0))
    e.ideas = SimpleNamespace(view=lambda: object())
    clock.t += 1
    with pytest.raises(TypeError):
        e._slow_parts()
    e.ideas = None
    assert e._slow_parts() == reference(e)
