"""docs/194 3.2 row 3: the forecast panel also carries the at-the-money contracts it scores, apart from `rows`."""
import json
from apex.engine import pred
from apex.predict import features as F
from tests.test_forecast_repairs import _feed, Tape


def test_near_contracts_are_published_apart_and_rows_are_unchanged():
    tp = Tape()
    exe = [(24950.0, 0, "exe"), (25050.0, 1, "exe"), (24900.0, 0, "held")]
    _feed(tp, F.WARM_S + 5, extra=exe)
    v = tp.p.panel()
    assert [(r["strike"], r["side"]) for r in v["rows"]] == [(24950.0, "CE"), (25050.0, "PE"), (24900.0, "CE")]
    near = {(r["strike"], r["side"]): r for r in v["near"]}
    assert set(near) == {(25000.0, "CE"), (25000.0, "PE")}
    for k, r in near.items():
        f = tp.p.cur[(k[0], 0 if k[1] == "CE" else 1)]["f"]
        assert r["tag"] == "near" and r["up"] == round(float(f["pT"][300]), 4) and r["down"] == round(float(f["pA"][300]), 4)
    assert json.loads(json.dumps(v)) == v
