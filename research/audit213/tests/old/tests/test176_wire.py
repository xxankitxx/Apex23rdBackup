"""Generated chart snapshots only, checked against the complete wire encoding."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from apex import engine_main as em, table


def _frame(rows, previous=None):
    text, cells = em._watch_series_part(rows, previous)
    assert text == table.dumps_part(rows)
    return dict(series=text, cells=cells)


def _point(i):
    return [float(i), 101.0, 51.0, 50.0, None]


def test_watch_unchanged_roll_correction_and_duplicate_start():
    rows = [_point(i) for i in range(721)]
    initial = _frame(rows)
    same = _frame(list(rows), initial)
    assert same["cells"] is initial["cells"]
    rows = rows[3:] + [_point(721), _point(722)]
    rolled = _frame(rows, same)
    rows[1][0] = rows[0][0]  # repeated timestamp, then drop the first
    repeated = _frame(rows, rolled)
    rows.pop(0)
    rows.append(_point(723))
    frame = _frame(rows, repeated)
    for index, value in enumerate((0.0, -0.0, math.inf, -math.inf, math.nan)):
        rows[-1][index] = value
        frame = _frame(rows, frame)
    rows[0][1] = 101
    frame = _frame(rows, frame)
    assert frame["series"] != initial["series"]
    assert not _frame([], frame)["cells"]


def test_mutable_cell_cannot_impersonate_an_immutable_type():
    class NumericMeta(type):
        def __eq__(cls, other):
            return other is float

    class Mutable(list, metaclass=NumericMeta):
        pass

    cell = Mutable([1])
    rows = [_point(1)]
    before = _frame(rows)
    rows.append([2.0, 1.0, 0.0, None, cell])
    pending = _frame(rows, before)
    cell.append(2)
    after = _frame(rows, pending)
    assert not pending["cells"] and not after["cells"]
    assert pending["series"] != after["series"]


@pytest.mark.parametrize("replacement", [
    [], [0.0] * 4, [0.0] * 6, tuple(_point(2)), [2., 1., 0., 0., False],
    [2., 1., 0., 0., np.float32("nan")], [2., 1., 0., 0., "],NaN Infinity"],
])
def test_changed_shape_or_type_invalidates_overlap(replacement):
    rows = [_point(i) for i in range(3)]
    frame = _frame(rows)
    rows[-1] = replacement
    assert not _frame(rows, frame)["cells"]


def test_nonfinite_roll_and_exact_shared_buffer(monkeypatch):
    rows = [_point(i) for i in range(5)]
    rows[2][3] = math.inf
    frame = _frame(rows)
    rows = rows[1:] + [[5., -0., math.nan, 1, None]]
    frame = _frame(rows, frame)
    blob = table.StateBlob.__new__(table.StateBlob)
    blob.shm = SimpleNamespace(buf=memoryview(bytearray(1024)))
    blob._seq = 0
    expected = table.dumps_part({"frame": 1, "series": rows}).encode()
    limit = blob.HDR.size + 16 + len(expected)
    monkeypatch.setattr(table.config, "STATE_BYTES", limit)
    blob.write_state({"frame": 1}, raw={"series": frame["series"]})
    assert blob.read() == (2, expected)
    assert not blob.last_state_oversize
    original = bytes(blob.shm.buf)
    monkeypatch.setattr(table.config, "STATE_BYTES", limit - 1)
    blob.write_state({"frame": 2}, raw={"series": frame["series"]})
    assert blob.last_state_oversize and bytes(blob.shm.buf) == original
    assert blob.read() == (2, None)
