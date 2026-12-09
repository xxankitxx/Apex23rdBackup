"""7 Dec 2026: the win chances beside a premium event (apex/engine/revprob.py)."""
import json
import math
import os

import numpy as np

from apex import config, greeks
from apex.engine import reach, revprob as RP

F, K, T = 25760.0, 25750.0, 1.2 / 365.0
MID = float(greeks.b76_price(F, K, T, 0.12, True))


def test_structure_is_a_proper_probability_and_feels_the_spread():
    a = RP.structure("CE", MID, 0.1, F, K, T, 6.0, 0.10)
    b = RP.structure("CE", MID, 3.0, F, K, T, 6.0, 0.10)
    for r in (a, b):
        assert all(0.0 <= v <= 1.0 for v in r[:3]) and abs(sum(r[:3]) - 1.0) < 1e-6
    assert b[0] < a[0] and b[1] > a[1]                    # a wider spread: the target further, the stop nearer
    assert abs(a[3] - 0.12) < 0.002                       # it recovers the implied volatility it was priced with
    slow, fast = RP.structure("CE", MID, 0.1, F, K, T, 2.0, 0.10), RP.structure("CE", MID, 0.1, F, K, T, 12.0, 0.10)
    assert slow[2] > fast[2] and fast[0] > slow[0]        # a slow index: "neither" grows, both ends shrink
    five = RP.structure("CE", MID, 0.1, F, K, T, 6.0, 0.05)
    assert five[2] < a[2]                                 # a 5 % corridor is left sooner than a 10 % one
    assert a[0] < 0.5 + 1e-9                              # decay and the spread are against the buyer: never above a coin
    assert RP.structure("CE", 0.2, 0.1, F, K, T, 6.0, 0.10) is None


def test_first_passage_agrees_with_a_simulation():
    """the formula under the structure, against 40,000 simulated paths (10-second steps, so slightly fewer touches)."""
    rng = np.random.default_rng(3)
    a, b, sig, mu, mins = 9.0, 7.0, 5.0, -0.05, 30.0
    n, dt = 180, mins / 180
    x = np.cumsum(mu * dt + sig * math.sqrt(dt) * rng.standard_normal((40000, n)), axis=1)
    up, dn = (x >= a), (x <= -b)
    tu = np.where(up.any(1), up.argmax(1), 10 ** 6); td = np.where(dn.any(1), dn.argmax(1), 10 ** 6)
    pu, pd, pn = reach.first_passage(a, b, sig, mins, mu)
    assert abs((tu < td).mean() - pu) < 0.03 and abs((td < tu).mean() - pd) < 0.03


def _toy_model(path):
    z = [0.0] * len(RP.FEATS); one = [1.0] * len(RP.FEATS)
    coef = [0.0] + [1.0 if k == "l_rv" else 0.0 for k in RP.FEATS]          # reproduces the formula exactly
    t = dict(mean=z, sd=one, coef=coef, boot=[coef, coef], reliability=[dict(lo=0.0, hi=1.0, n=500, said=0.4, happened=0.41, ev_n=50, ev_happened=0.4)])
    json.dump({"ok": True, "feats": list(RP.FEATS), "days": 33, "from": "a", "to": "b", "targets": {k: t for k in RP.TARGETS}}, open(path, "w"))


def test_model_predicts_inside_bounds_and_never_without_a_file(tmp_path):
    assert RP.Model.load(str(tmp_path / "none.json")) is None
    p = str(tmp_path / "m.json"); _toy_model(p)
    m = RP.Model.load(p)
    f = RP.features("CE", MID, 0.4, F, K, T, 6.0, 120, 1, "sat", 4.0, 3.0, 2.5, 2.5)
    assert f["win10"]["sat"] == 1.0 and f["win10"]["tight"] == 1.0 and f["win10"]["both_up"] == 1.0
    out = m.predict(f)
    for t in RP.TARGETS:
        v = out[t]
        assert 0.0 < v["lo"] <= v["p"] <= v["hi"] < 1.0 and v["edge"] is False
    assert out["win10"]["p"] + out["lose10"]["p"] <= 1.0 + 1e-9 and out["win5"]["p"] + out["lose5"]["p"] <= 1.0 + 1e-9
    st = RP.structure("CE", MID, 0.4, F, K, T, 6.0, 0.10)
    assert abs(out["win10"]["p"] - st[0]) < 0.01                                # the toy weights pass the formula through
    assert m.reliability("win10", out["win10"]["p"])["n"] == 500
    cl = json.load(open(p))
    for t in RP.TARGETS:
        cl["targets"][t].update(p_min=0.45, p_max=0.55)
    json.dump(cl, open(p, "w"))
    o2 = RP.Model.load(p).predict(f)                                            # outside the checked range: held at the edge and marked
    assert all(0.45 <= o2[t]["p"] <= 0.55 for t in RP.TARGETS) and any(o2[t]["edge"] for t in RP.TARGETS)
    bad = json.load(open(p)); bad["feats"] = ["x"]; json.dump(bad, open(p, "w"))
    assert RP.Model.load(p) is None                                             # a model built for other inputs is refused


def test_the_fitted_model_on_file_is_calibrated_out_of_sample():
    """the file the live panel reads: on left-out days, wherever it spoke 300+ times, what it said and what happened
    are within 4 points or three standard errors; it is no worse than the plain rate on first-flag events; and it
    only speaks inside the range it was checked in."""
    path = os.path.join(config.ROOT, "data", "learning", "premium_prob.json")
    if not os.path.exists(path):
        import pytest
        pytest.skip("no fitted model on this machine")
    d = json.load(open(path))
    for t in RP.TARGETS:
        w = d["targets"][t]
        big = [r for r in w["reliability"] if r["n"] >= 300]
        assert big, t
        for r in big:
            se = math.sqrt(r["happened"] * (1 - r["happened"]) / r["n"])
            assert abs(r["said"] - r["happened"]) <= max(0.04, 3 * se), (t, r)
        assert 0.1 <= w["p_min"] < w["p_max"] <= 0.9, t
        assert w["cv"]["brier_model"] <= w["cv"]["brier_plain"] + 0.002, t
        assert len(w["boot"]) >= 100
