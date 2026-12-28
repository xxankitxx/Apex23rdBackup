"""Display-only scalar, wire and cache correctness checks on generated data."""
from decimal import Decimal
import math
import sys

import numpy as np
import pytest

from apex import engine_main as em, table
from apex.engine.dashboard_evidence import attach_quotes


def test_quantity_wire_values_and_conversion_errors():
    class Fraction(float):
        def is_integer(self):
            raise AssertionError("convert to native float first")

    for x in (-0., 0., -12., -1.5, 2.5, 3.5, -.5, math.nextafter(.5, 1.),
              math.ulp(0.), 2 ** 62 + 1, sys.float_info.max, -math.inf, math.nan,
              Decimal("-0"), np.float32(5.25), np.int64(123), Fraction(1.1),
              False, "1.5", "unknown", None):
        expected = em.fnum(x, 0)
        actual = em._display_quantity(x)
        assert type(actual) is type(expected)
        assert table.dumps_part(actual) == table.dumps_part(expected)
    with pytest.raises(OverflowError):
        em._display_quantity(10 ** 1000)


def test_quote_clock_rounding_wire_types_and_missing_prints():
    now = 1024.
    ticks = [-2000, -500, 0, 49999, 50001, 100494000, 500000000, 500000000]
    snap = np.zeros(len(ticks), dtype=table.ROW_DTYPE)
    snap["recv_ns"] = int(now * 1e9) - np.array(ticks)
    snap["depth_ns"] = snap["recv_ns"][::-1].copy()
    snap["ltt"] = now
    snap["ltt"][-3:] = [now - .101, now + .001, np.nan]
    state = {key: [dict(id=i) for i in range(len(ticks))] for key in ("heroes", "eq")}
    original = snap.tobytes()
    attach_quotes(state, snap, now, 0, .1, "generated")
    assert snap.tobytes() == original
    assert state["published_s"] == now
    for i, (hero, stock) in enumerate(zip(state["heroes"], state["eq"])):
        def expected(column):
            dt = now - int(snap[column][i]) / 1e9
            return max(0, round(dt, 4)) if dt >= -1e-6 else None

        quote = expected("recv_ns")
        stamp = float(snap["ltt"][i])
        trade = round(now - stamp, 3) if 0 < stamp <= now else None
        age = max(quote, trade) if None not in (quote, trade) else None
        actual = [hero["age_s"], hero["depth_age_s"], stock["age_s"]]
        assert table.dumps_part(actual) == table.dumps_part([quote, expected("depth_ns"), age])


@pytest.mark.parametrize("field", ["capital", "name", "pnl_pts", "pnl_rs"])
def test_custom_numeric_types_cannot_reuse_mutated_variant_rows(field):
    class PretendNumber(type):
        def __eq__(cls, other):
            return other is float or other is str

    class Mutable(list, metaclass=PretendNumber):
        def __round__(self, nd):
            return round(self[0], nd)

        def __neg__(self):
            return -self[0]

    value = Mutable([30.])
    book = em.paper.Book("A", {}, "")
    if field in ("capital", "name"):
        setattr(book, field, value)
    else:
        totals = list(book._stats_totals())
        totals[3 if field == "pnl_pts" else 4] = value
        book._stats = tuple(totals)
    books = {"A": book}
    first, rows = em._variant_part(books, None)
    assert first == table.dumps_part([book.stats()])
    value[0] = 50.
    second, _ = em._variant_part(books, dict(variants=first, variant_rows=rows))
    assert second == table.dumps_part([book.stats()])
    assert second != first
