"""Generated photos must match the default encoder byte for byte."""
import json
import sys

import pytest

from apex.engine import paper


def photo():
    keys = ['field %r', '%(a)s', '%%', 'a"b', '\n', '\U0001f300', '\ud83c\udf00',
            '\\', '%99999999s', '', 'x\x00', '%', '%, "q', 'q']
    return {key: i / 17.0 for i, key in enumerate(keys + [f"f{i}" for i in range(128)])}


def test_wide_float_photo_revisions_and_immutable_text():
    first = photo()
    old = paper._flat_photo(first, None)
    assert paper._flat_photo(first.copy(), old) is old
    current = {k: -v for k, v in first.items()}
    current.update(f0=sys.float_info.max, f1=5e-324, f2=-0.0, f3=1e-9)
    cached = paper._flat_photo(current, old)
    assert cached[2] == json.dumps(current)
    assert old[2] == json.dumps(first)
    assert all(a is b for a, b in zip(current.values(), cached[1]))
    for value in (float("nan"), float("-inf"), float("inf"), 10**400, True, None, '"q": 5', -0.0):
        current = {k: i / 3 for i, k in enumerate(current)}
        current["f112"] = value
        cached = paper._flat_photo(current, cached)
        assert cached[2] == json.dumps(current)
        assert paper._flat_photo(current, cached) is cached


@pytest.mark.parametrize("count", [1, 2, 3, 4, 5, 6, 7, 8])
def test_sparse_edits_with_escaped_fields_and_renaming(count):
    current = photo()
    cached = paper._flat_photo(current, None)
    for i, name in enumerate(("field %r", "q", "f7", "f18", "f44", "f75", "f82", "f127")[:count]):
        current[name] = [0, False, -0.0, 1.0, None, '", "q": 1', "abc", 125][i]
    cached = paper._flat_photo(current, cached)
    assert cached[2] == json.dumps(current)
    current['\ud83c\udf00'] = -0.0
    current['f8'] = current.pop('f8')
    assert paper._flat_photo(current, cached)[2] == json.dumps(current)


def test_custom_scalar_and_keys_cannot_enter_float_format():
    class Number(float):
        def __repr__(self):
            raise AssertionError("custom repr must never run")

    class Name(str):
        pass

    current = photo()
    cached = paper._flat_photo(current, None)
    assert paper._flat_photo({k: Number(v) for k, v in current.items()}, cached) is None
    assert paper._flat_photo({Name(k): -v for k, v in current.items()}, cached) is None
