"""28 Nov (docs/116): the reach card — first-passage arithmetic and its place in the entry explanation."""
import math
import random

from apex.engine import reach as R
from apex.engine.trade_conviction import compute_trade_conviction


class _Book:
    name = "apex_edge"
    p = {"prem_tgt": 20.0, "prem_stop": 10.0, "max_hold_s": 1800}

    def __init__(self, pb=None):
        self.ctl = {"pb_trade": pb} if pb else {}
        self.pos = None


def _ctx(v=90.0, **kw):
    c = {"spot": 25800.0, "fut": 25850.0, "now_s": 1000.0, "edge": {"v_min30": v}, "regime": {"state": "NORMAL"}}
    c.update(kw)
    return c


OPT = {"strike": 25800, "rr": "PE", "ltp": 187.0, "bid": 186.6, "delta": -0.54, "gamma": 0.0011, "theta_min": -0.05, "iv": 14.7}


def test_first_passage_matches_a_simulated_walk():
    rnd = random.Random(7)
    a, b, sig, T = 40.0, 35.0, 12.0, 30.0
    n, steps, up, dn = 4000, 600, 0, 0
    sd = sig * math.sqrt(T / steps)
    for _ in range(n):
        x = 0.0
        for _ in range(steps):
            x += rnd.gauss(0.0, sd)
            if x >= a:
                up += 1
                break
            if x <= -b:
                dn += 1
                break
    pu, pd, pn = R.first_passage(a, b, sig, T)
    assert abs(pu + pd + pn - 1.0) < 1e-9
    assert abs(pu - up / n) < 0.04 and abs(pd - dn / n) < 0.04      # a discrete walk hits a little less often


def test_first_passage_limits_and_symmetry():
    pu, pd, _ = R.first_passage(30.0, 30.0, 10.0, 30.0)
    assert abs(pu - pd) < 1e-9
    slow = R.first_passage(68.0, 34.0, 5.0, 30.0)[0]
    fast = R.first_passage(68.0, 34.0, 20.0, 30.0)[0]
    assert slow < 0.02 < fast < 34.0 / 102.0 + 1e-6                 # never above the no-clock value b / (a + b)
    assert R.first_passage(68.0, 34.0, 10.0, 30.0, mu=0.5)[0] > R.first_passage(68.0, 34.0, 10.0, 30.0)[0]
    assert R.first_passage(0.0, 34.0, 10.0, 30.0) is None


def test_need_points_inverts_the_delta_gamma_expansion():
    x = R.need_points(40.0, -0.54, 0.0011, True)
    assert abs(0.54 * x + 0.5 * 0.0011 * x * x - 40.0) < 1e-6
    y = R.need_points(18.0, 0.54, 0.0011, False)
    assert abs(0.54 * y - 0.5 * 0.0011 * y * y - 18.0) < 1e-6
    assert y > 18.0 / 0.54                                           # gamma works against a falling premium's distance


def test_reach_card_numbers_and_wording():
    c = R.reach(_ctx(), OPT, 187.0, _Book())
    assert c["status"] == R.VERIFIED
    assert 60 < c["need"]["20"] < 75 and 28 < c["need"]["stop"] < 36
    assert c["p"]["10"] > c["p"]["20"] > c["p"]["30"] > 0
    assert 10 < c["p"]["20"] < 30                                    # nowhere near the old 53-74 %
    assert abs(c["p"]["20"] + c["p_stop_first"] + c["p_clock"] - 100.0) < 0.2
    assert "in 100" in c["commentary"] and "points" in c["commentary"]


def test_reach_is_unavailable_without_its_inputs_and_never_guesses():
    assert R.reach(_ctx(v=None), OPT, 187.0, _Book())["status"] == "unavailable"
    assert R.reach(_ctx(), dict(OPT, gamma=None), 187.0, _Book())["p"] == {}
    assert R.reach({"spot": 1.0}, OPT, 187.0, None)["status"] == "unavailable"


def test_other_exit_policies_are_marked_unverified():
    b = _Book()
    b.p = {"prem_hard_stop": 20.0}
    assert R.reach(_ctx(), OPT, 187.0, b)["status"] == R.UNVERIFIED


def test_pullback_speed_class():
    fast = _Book({"rng": 70.0, "f": 0.5})
    c = R.reach(_ctx(pb={"ext_t": 925.0}), OPT, 187.0, fast)        # 35 points in 75 s = 28 points a minute
    assert c["speed"]["cls"] == "FAST" and abs(c["speed"]["pts_per_min"] - 28.0) < 0.1
    slow = _Book({"rng": 94.0, "f": 0.5})
    c = R.reach(_ctx(pb={"ext_t": 676.0}), OPT, 187.0, slow)        # 47 points in 324 s = 8.7 points a minute
    assert c["speed"]["cls"] == "SLOW" and "forward check" in c["commentary"]


def test_conviction_carries_the_reach_numbers_when_they_exist():
    res = compute_trade_conviction(_ctx(pb={"ext_t": 925.0}), dict(OPT, entry=187.0), _Book({"rng": 70.0, "f": 0.5}), "PE pullback")
    assert res["probability_status"] == R.VERIFIED
    assert res["p_10"] > res["p_20"] > res["p_30"] > 0
    assert res["tier"] in ("FAST-MARKET", "NORMAL-MARKET", "SLOW-MARKET") and res["reach"]["speed"]["cls"] == "FAST"
    assert "IN 100" in res["badge"]
    assert "IN 100" in res["directive"] and res["expected_peak"] is None


def test_conviction_keeps_no_odds_without_market_speed():
    res = compute_trade_conviction({"spot": 25800.0, "regime": {"state": "NORMAL"}}, dict(OPT, entry=187.0), _Book(), "PE pullback")
    assert res["p_20"] is None and res["probability_status"] == "uncalibrated"
