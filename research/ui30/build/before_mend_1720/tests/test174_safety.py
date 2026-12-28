"""Adversarial, generated values exercise the save fast path and the ordinary JSON fallback."""
import json

import pytest

from apex.engine import paper


class _FoldedKey(str):
    def __hash__(self):
        return hash(self.casefold())

    def __eq__(self, other):
        return self.casefold() == str(other).casefold()


class _EqualToInt(type):
    def __hash__(cls):
        return hash(int)

    def __eq__(cls, other):
        return other is int or other is cls


class _Mutable(metaclass=_EqualToInt):
    text = "before"

    def __str__(self):
        return self.text


@pytest.mark.parametrize("field", ["weather_hold", "weather_trig"])
@pytest.mark.parametrize("closed", [False, True])
def test_marker_cannot_overwrite_nested_field(field, closed):
    value = [{"p": 1}, {"p": 2}] if field == "weather_hold" else {str(i): i for i in range(64)}
    pos = {_FoldedKey(field.upper()): value, "nested": {field: None}}
    if closed:
        pos = paper.ClosedTrade(pos)
    obj = pos if closed else {"pos": pos}
    photos = {}
    assert paper._snapshot_text(obj, pos, None, photos, 1) == json.dumps(obj, default=str)


@pytest.mark.parametrize("field", ["weather_hold", "weather_trig"])
def test_type_equality_cannot_hide_mutable_values(field):
    sensor = _Mutable()
    photo = {str(i): i for i in range(64)}
    photo["observation"] = sensor
    pos = {field: [photo, {"p": 2}] if field == "weather_hold" else photo}
    obj = {"pos": pos}
    photos = {}
    for observation in ("before", "after"):
        sensor.text = observation
        assert paper._head_text(obj, 1, photos) == json.dumps(obj, default=str)
