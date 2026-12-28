"""23 Dec: the Lab's shortcuts give the same bytes and the same numbers as the long way."""
import json

import numpy as np

from apex.forecast_lab import core as C
from apex.forecast_lab import live as L
from apex.table import clean
from tests.test_forecast_lab import run, tape


def slow(o):
    return json.dumps(clean(o), separators=(",", ":"), default=str, allow_nan=False)


def test_the_payload_text_is_what_the_cleaned_payload_gives():
    good = dict(a=1, b=[1.5, None, "₹", True], c=dict(d=np.float64(2.5), e=np.int64(3), f=np.float32(0.5)), g=(1, 2))
    bad = dict(good, x=[float("nan"), dict(y=float("inf"))], z=np.float32("nan"), w=np.float64("nan"))
    for o in (good, bad):
        assert L.dumps_payload(o) == slow(o)
    assert json.loads(L.dumps_payload(bad))["x"] == [None, {"y": None}]


def test_the_cleaning_walk_runs_only_when_a_number_is_bad(monkeypatch):
    seen = []
    monkeypatch.setattr(L, "clean", lambda o: seen.append(1) or clean(o))
    L.dumps_payload(dict(a=[1.0] * 50))
    assert not seen
    L.dumps_payload(dict(a=[1.0, float("nan")]))
    assert seen


def test_option_rows_kept_between_simulations_equal_rows_built_afresh():
    lab, rs = C.Lab(n_paths=200), tape(930)
    run(lab, rs[:910])
    kept = 0
    for r in rs[910:]:
        lab.step(r)
        sim = lab.last
        kept += getattr(lab, "_opt_rows", (None,))[0] is sim            # this second starts from the kept rows
        a = L.dumps_payload(lab.panel()["options"])
        lab._opt_rows = None
        assert a == L.dumps_payload(lab.panel()["options"]) and lab._opt_rows[0] is sim
    assert 10 <= kept < 20                                              # and a new simulation rebuilds them
