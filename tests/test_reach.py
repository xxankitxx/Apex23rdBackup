"""28 Nov (docs/116, docs/118): the reach card — first-passage arithmetic and its place in the entry explanation."""
import datetime
import math
import random

from apex.engine import reach as R
from apex.engine.trade_conviction import compute_trade_conviction

PB = {"rng": 70.0, "f": 0.5}


class _Book:
    name = "apex_edge"
    p = {"prem_tgt": 20.0, "prem_stop": 10.0, "max_hold_s": 1800, "entry_mode": "pullback"}

    def __init__(self, pb=PB):
        self.ctl = {"pb_trade": pb} if pb else {}
        self.pos = None


class _Orb:
    name = "spot_orb45"
    p = {"entry_mode": "orb", "prem_hard_stop": 20.0, "pb_flatten": (15, 0)}
    pos = None

    def __init__(self, stop=25905.0):
        self.ctl = {"orb_trade": {"d": -1, "stop": stop, "or_hi": stop, "or_lo": 25801.0}}


def _ctx(v=90.0, **kw):
    c = {"spot": 25800.0, "fut": 25850.0, "now_s": 1000.0, "edge": {"v_min30": v}, "regime": {"state": "NORMAL"},
         "now_dt": datetime.datetime(2026, 11, 27, 10, 25)}
    c.update(kw)
    return c


OPT = {"strike": 25800, "rr": "PE", "ltp": 187.0, "bid": 186.6, "delta": -0.54, "gamma": 0.0011, "theta_min": -0.05, "iv": 14.7}


def _walk(a, b, sig, T, mu, n=4000, steps=600, seed=7):
    rnd = random.Random(seed)
    up = dn = 0
    sd, dx = sig * math.sqrt(T / steps), mu * T / steps
    for _ in range(n):
        x = 0.0
        for _ in range(steps):
            x += dx + rnd.gauss(0.0, sd)
            if x >= a:
                up += 1
                break
            if x <= -b:
                dn += 1
                break
    return up / n, dn / n


def test_first_passage_matches_a_simulated_walk():
    a, b, sig, T = 40.0, 35.0, 12.0, 30.0
    up, dn = _walk(a, b, sig, T, 0.0)
    pu, pd, pn = R.first_passage(a, b, sig, T)
    assert abs(pu + pd + pn - 1.0) < 1e-9
    assert abs(pu - up) < 0.04 and abs(pd - dn) < 0.04              # a discrete walk hits a little less often


def test_first_passage_with_a_drag_matches_a_simulated_walk():
    a, b, sig, T, mu = 60.0, 70.0, 9.0, 240.0, -0.09                # the opening-range book's shape: hours, theta drag
    up, dn = _walk(a, b, sig, T, mu, steps=2400)
    pu, pd, _ = R.first_passage(a, b, sig, T, mu=mu)
    assert abs(pu - up) < 0.04 and abs(pd - dn) < 0.04


def test_first_passage_limits_and_symmetry():
    pu, pd, _ = R.first_passage(30.0, 30.0, 10.0, 30.0)
    assert abs(pu - pd) < 1e-9
    slow = R.first_passage(68.0, 34.0, 5.0, 30.0)[0]
    fast = R.first_passage(68.0, 34.0, 20.0, 30.0)[0]
    assert slow < 0.02 < fast < 34.0 / 102.0 + 1e-6                 # never above the no-clock value b / (a + b)
    assert R.first_passage(68.0, 34.0, 10.0, 30.0, mu=0.5)[0] > R.first_passage(68.0, 34.0, 10.0, 30.0)[0]
    assert R.first_passage(0.0, 34.0, 10.0, 30.0) is None
    assert R.first_passage(60.0, 30.0, 0.05, 30.0, mu=-0.09) == (0.0, 1.0, 0.0)     # a dead market: no overflow, the drag wins
    assert R.first_passage(60.0, 30.0, 0.05, 300.0, mu=0.5)[0] == 1.0


def test_need_points_inverts_the_delta_gamma_expansion():
    x = R.need_points(40.0, -0.54, 0.0011, True)
    assert abs(0.54 * x + 0.5 * 0.0011 * x * x - 40.0) < 1e-6
    y = R.need_points(18.0, 0.54, 0.0011, False)
    assert abs(0.54 * y - 0.5 * 0.0011 * y * y - 18.0) < 1e-6
    assert y > 18.0 / 0.54                                           # gamma works against a falling premium's distance


def test_reach_card_numbers_and_wording():
    c = R.reach(_ctx(), OPT, 187.0, _Book())
    assert c["status"] == R.VERIFIED and c["version"] == 2 and c["kind"] == "pullback"
    assert 60 < c["need"]["20"] < 75 and 28 < c["need"]["stop"] < 40
    assert c["p"]["10"] > c["p"]["20"] > c["p"]["30"] > 0
    assert 5 < c["p"]["20"] < 30                                     # nowhere near the old 53-74 %
    assert abs(c["p"]["20"] + c["p_stop_first"] + c["p_clock"] - 100.0) < 0.2
    assert "in 100" in c["commentary"] and "points" in c["commentary"]


def test_the_pullback_correction_lowers_the_stop_chance_not_the_order():
    """Version 1 overstated the stop (56-60 predicted, 45-48 happened): the slower market after the entry and the early
    bounce must both pull the stop chance down."""
    plain = R.reach(_ctx(), OPT, 187.0, _Book(pb=None))              # no pullback: speed as measured, no bounce
    pb = R.reach(_ctx(), OPT, 187.0, _Book())
    assert plain["status"] == R.UNVERIFIED and plain["kind"] == "other"
    assert pb["p_stop_first"] < plain["p_stop_first"] - 5.0
    assert pb["p_clock"] > plain["p_clock"]
    assert R.reach(_ctx(v=160.0), OPT, 187.0, _Book())["p"]["20"] > pb["p"]["20"]     # a faster market still ranks higher


def test_theta_is_a_drag_not_a_lump():
    cheap = R.reach(_ctx(), dict(OPT, theta_min=-0.01), 187.0, _Book())
    dear = R.reach(_ctx(), dict(OPT, theta_min=-0.30), 187.0, _Book())
    assert cheap["need"]["20"] == dear["need"]["20"]                 # the distance is the premium's, not the rent's
    assert dear["p"]["20"] < cheap["p"]["20"] and dear["p_stop_first"] > cheap["p_stop_first"]


def test_reach_is_unavailable_without_its_inputs_and_never_guesses():
    assert R.reach(_ctx(v=None), OPT, 187.0, _Book())["status"] == "unavailable"
    assert R.reach(_ctx(), dict(OPT, gamma=None), 187.0, _Book())["p"] == {}
    assert R.reach({"spot": 1.0}, OPT, 187.0, None)["status"] == "unavailable"


def test_other_exit_policies_are_marked_unverified():
    b = _Book()
    b.p = {"prem_hard_stop": 20.0}
    assert R.reach(_ctx(), OPT, 187.0, b)["status"] == R.UNVERIFIED
    b = _Book()
    b.p = dict(_Book.p, prem_stop=7.0)                               # a pullback entry on another bracket
    assert R.reach(_ctx(), OPT, 187.0, b)["status"] == R.UNVERIFIED


def test_opening_range_book_uses_its_own_stop_and_clock():
    c = R.reach(_ctx(), OPT, 187.0, _Orb())
    assert c["status"] == R.VERIFIED_SHOWN and c["kind"] == "orb"
    assert abs(c["minutes"] - 275.0) < 0.01                          # 10:25 to the 15:00 flatten
    assert c["speed_after"] == 1.0 and c["bounce_pts"] == 0.0        # nothing fitted for this book
    assert 35 < c["p"]["20"] < 60 and c["p"]["10"] > c["p"]["20"] > c["p"]["30"]
    assert "shows" in c["commentary"] and "books at the first level" in c["commentary"]
    near = R.reach(_ctx(), OPT, 187.0, _Orb(stop=25825.0))           # the far edge only 25 points away: it is the stop
    assert near["need"]["stop"] == 25.0 and near["p"]["20"] < c["p"]["20"]
    late = R.reach(_ctx(now_dt=datetime.datetime(2026, 11, 27, 14, 30)), OPT, 187.0, _Orb())
    assert late["p"]["20"] < c["p"]["20"]                            # half an hour left
    blind = R.reach(_ctx(now_dt=None), OPT, 187.0, _Orb())           # no clock: a guide only
    assert blind["status"] == R.UNVERIFIED


def test_pullback_speed_class():
    c = R.reach(_ctx(pb={"ext_t": 925.0}), OPT, 187.0, _Book())     # 35 points in 75 s = 28 points a minute
    assert c["speed"]["cls"] == "FAST" and abs(c["speed"]["pts_per_min"] - 28.0) < 0.1
    slow = _Book({"rng": 94.0, "f": 0.5})
    c = R.reach(_ctx(pb={"ext_t": 676.0}), OPT, 187.0, slow)        # 47 points in 324 s = 8.7 points a minute
    assert c["speed"]["cls"] == "SLOW" and "forward check" in c["commentary"]


def test_conviction_carries_the_reach_numbers_when_they_exist():
    res = compute_trade_conviction(_ctx(pb={"ext_t": 925.0}), dict(OPT, entry=187.0), _Book(), "PE pullback")
    assert res["probability_status"] == R.VERIFIED
    assert res["p_10"] > res["p_20"] > res["p_30"] > 0
    assert res["tier"] in ("FAST-MARKET", "NORMAL-MARKET", "SLOW-MARKET") and res["reach"]["speed"]["cls"] == "FAST"
    assert "IN 100" in res["badge"]
    assert "IN 100" in res["directive"] and res["expected_peak"] is None
    orb = compute_trade_conviction(_ctx(), dict(OPT, entry=187.0), _Orb(), "spot broke the opening range low")
    assert orb["probability_status"] == R.VERIFIED_SHOWN and orb["tier"] in ("NORMAL-MARKET", "SLOW-MARKET")


def test_conviction_keeps_no_odds_without_market_speed():
    res = compute_trade_conviction({"spot": 25800.0, "regime": {"state": "NORMAL"}}, dict(OPT, entry=187.0), _Book(), "PE pullback")
    assert res["p_20"] is None and res["probability_status"] == "uncalibrated"


def test_outcome_reads_a_closed_trade_against_its_own_card():
    card = R.reach(_ctx(), OPT, 187.0, _Book())
    t = {"conviction": {"reach": card}, "reason": "STOP (premium -10.2 %)", "entry": 187.0, "best_prem": 190.0}
    o = R.outcome(t)
    assert o["kind"] == "pullback" and o["stopped"] and not o["hit20"] and o["p20"] == card["p"]["20"]
    assert R.outcome(dict(t, reason="TARGET (premium +20.1 %)"))["hit20"]
    assert R.outcome({"conviction": {"reach": dict(card, version=1)}, "reason": "TIME"}) is None      # an old card is not scored
    assert R.outcome({"reason": "TIME"}) is None
    oc = R.reach(_ctx(), OPT, 187.0, _Orb())
    o = R.outcome({"conviction": {"reach": oc}, "reason": "BOOK at PDL 25734.0", "entry": 187.0, "best_prem": 226.0})
    assert o["kind"] == "orb" and o["hit20"] and not o["stopped"]


def test_reach_score_counts_each_book_once(tmp_path):
    import json
    from apex import reach_score as S
    card, oc = R.reach(_ctx(), OPT, 187.0, _Book()), R.reach(_ctx(), OPT, 187.0, _Orb())
    won = {"conviction": {"reach": card}, "reason": "TARGET (premium +20.4 %)", "entry": 187.0, "best_prem": 225.0}
    lost = dict(won, reason="STOP (premium -10.1 %)", best_prem=188.0)
    day = {"apex_edge": {"trades": [won, lost]},
           "conductor": {"trades": [dict(won, src="apex_edge"), dict(lost, src="apex_edge")]},      # the account's copies
           "spot_orb45": {"trades": [{"conviction": {"reach": oc}, "reason": "LOCK", "entry": 187.0, "best_prem": 200.0}]},
           "old_book": {"trades": [{"reason": "TIME"}]}}
    (tmp_path / "2026-12-01.json").write_text(json.dumps(day), encoding="utf-8")
    found = S.collect(str(tmp_path))
    assert sorted(found) == [("apex_edge", "pullback"), ("spot_orb45", "orb")]
    n, pred, hap, se = S.tally(found[("apex_edge", "pullback")], "p20", "hit20")
    assert n == 2 and hap == 50.0 and abs(pred - card["p"]["20"]) < 1e-9 and se > 0
    txt = S.report(found)
    assert "apex_edge (pullback): 2 trades" in txt and "happened 50 in 100" in txt
    assert "No closed trade" in S.report(S.collect(str(tmp_path), "2027"))
