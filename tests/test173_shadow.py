"""Background writer equivalence, including invalid observations."""
import json
import numpy as np
import pytest
from apex.engine import indpanel


@pytest.mark.parametrize("value", [
    [1, True, 1.0, None, -0.0, "₹Infinity", "NaN"],
    {"entry": np.int64(4000), "bid": np.float32(1.2), "flag": np.bool_(True)},
    [1, np.nan, np.float64(-np.inf), 20.],
    [np.float32(np.nan), np.int32(78), float("inf")],
    [np.array([1, 2]), ("key", None), "\t\\slash"],
])
def test_write_shadow_byte_equivalence(value, tmp_path):
    a, b = tmp_path/"first.json", tmp_path/"second.json"
    view = {"rows":[dict(trades=[dict(a=value)], name="x", n=9)], "rec_days":4}
    indpanel.write_json(str(a), indpanel._clean(view))
    indpanel.write_shadow(str(b), view)
    assert a.read_bytes() == b.read_bytes()
    assert json.loads(b.read_bytes())["rows"][0]["name"] == "x"


def test_ordinary_shadow_omits_recursive_walk(monkeypatch):
    monkeypatch.setattr(indpanel, "_clean", lambda *_: pytest.fail("recursive cleanup"))
    monkeypatch.setattr(indpanel, "_write_payload", lambda _, text: text)
    assert indpanel.write_shadow("", {"a": [True, "CE", 100.]}) == '{"a":[true,"CE",100.0]}'

