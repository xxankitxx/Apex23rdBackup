"""State publication regression tests using local bytearrays only."""
import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from apex import table


def _blob(size=4096):
    blob = table.StateBlob.__new__(table.StateBlob)
    buf = bytearray(b"!" * size)
    blob.HDR.pack_into(buf, 0, 6, 3)
    blob.shm = SimpleNamespace(buf=memoryview(buf))
    blob._seq = 0
    return blob


def _original(obj, raw):
    data = table.dumps_part(obj)
    if raw:
        extra = ",".join(f"{json.dumps(k)}:{v}" for k, v in raw.items())
        data = data[:-1] + ("," if len(data) > 2 else "") + extra + "}"
    return data.encode()


@pytest.mark.parametrize("obj,raw", [
    ({}, None), ({}, {}), ({}, {"empty": "{}"}),
    ({"x": -0.0}, {"x": "2", 'q"\\': '"₹"', "😄": "[true,null]"}),
    ({"k": [None, True, -2, 0.25]}, {5: 4, False: None}),
    ({"m": "NaN Infinity", "arr": np.array([np.nan, np.inf])}, {"t": "1e-8"}),
    ({"nested": {"a": (math.inf, -math.inf, math.nan)}}, {"a": "[]", "b": "{}"}),
])
def test_splice_order_and_entire_buffer(obj, raw):
    blob = _blob()
    expected = _original(obj, raw)
    before = bytes(blob.shm.buf)
    blob.write_state(obj, raw)
    assert bytes(blob.shm.buf) == (blob.HDR.pack(8, len(expected)) + expected
                                   + before[blob.HDR.size + len(expected):])
    assert blob.read() == (8, expected)
    assert blob.read() == (8, None)


def test_clean_preserves_numpy_and_float_subclasses():
    class Special(float):
        def __eq__(self, other):
            return False

    state = [0, False, None, 1.0, -0.0, math.nan, math.inf, -math.inf,
             np.float32(2.5), np.int32(4), np.float64(math.inf), Special(0.5)]
    expected = [0, False, None, 1.0, -0.0, None, None, None, 2.5, 4, None, None]
    assert table.clean(state) == expected
    assert table.dumps_part(state) == json.dumps(expected, separators=(",", ":"))
    assert math.isnan(state[5])


def test_capacity_uses_utf8_bytes_and_skips_oversize(monkeypatch):
    blob = _blob()
    raw = {"value": '"₹"'}
    expected = _original({}, raw)
    monkeypatch.setattr(table.config, "STATE_BYTES", blob.HDR.size + 16 + len(expected))
    blob.write_state({}, raw)
    assert blob.read() == (8, expected)
    before = bytes(blob.shm.buf)
    assert not blob.last_state_oversize
    blob.write_state({}, {"value": '"₹1"'})
    assert blob.last_state_oversize
    assert bytes(blob.shm.buf) == before
    assert blob.read() == (8, None)


def test_error_precedes_write():
    blob = _blob()
    before = bytes(blob.shm.buf)
    circular = []
    circular.append(circular)
    for obj, raw, error in [
        (circular, None, ValueError), ({math.inf: 1}, None, ValueError),
        ({"bad": object()}, None, TypeError), ({}, {object(): "1"}, TypeError),
        ({"a": 1}, {"x": '"\ud800"'}, UnicodeEncodeError),
    ]:
        with pytest.raises(error) as original:
            _original(obj, raw)
        with pytest.raises(error) as actual:
            blob.write_state(obj, raw)
        assert actual.value.args == original.value.args
        assert bytes(blob.shm.buf) == before


def test_payload_copy_failure_leaves_odd_header():
    blob = _blob(size=16)
    with pytest.raises(ValueError):
        blob.write_state({}, {"oversize_for_mock": "true"})
    assert blob.HDR.unpack_from(blob.shm.buf) == (7, 0)
    assert blob.read() == (7, None)
