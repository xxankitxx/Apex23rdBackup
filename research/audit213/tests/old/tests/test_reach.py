"""28-29 Nov (docs/116, docs/118): the reach card — first-passage arithmetic and its place in the entry explanation.
Rewritten 29 Nov after a review showed 35 of 44 one-line bugs passing the first version: cards are now pinned to
numbers, both option sides are used, and every rule that decides a status has its own case."""
import datetime
import json
import math

import pytest

from apex import config
from apex.engine import reach as R
from apex.engine.trade_conviction import compute_trade_conviction

PB = {"rng": 70.0, "f": 0.5}
DAY = datetime.datetime(2026, 11, 27, 10, 25)            # a Friday; the options below expire on 1 Dec


class _Book:
    name = "apex_edge"

    def __init__(self, pb=PB, ep="SPOT-PULLBACK", **over):
        self.p = dict(config.VARIANTS["apex_edge"], **over)          # the real book, not a stand-in
        self.ctl = dict({"pb_trade": pb} if pb else {}, ep_type=ep)
        self.pos = None


class _Orb:
    name = "spot_orb45"
    pos = None

    def __init__(self, d=-1, stop=25905.0, **over):
        # 1 Dec: the live book's stop is 10 % now (owner). The card is checked for a 20 % stop only, so these tests
        # hold the stop at 20 % unless a test passes its own; the live value is tested below as a guide.
        self.p = dict(config.VARIANTS["spot_orb45"], **{"prem_hard_stop": 20.0, **over})
        self.ctl = {"orb_trade": {"d": d, "stop": stop, "or_hi": 25905.0, "or_lo": 25801.0}, "ep_type": "ORB"}


def _ctx(v=72.0, **kw):
    c = {"spot": 25800.0, "fut": 25850.0, "now_s": 1000.0, "edge": {"v_min30": v}, "regime": {"state": "NORMAL"}, "now_dt": DAY}
    c.update(kw)
    return c


PE = {"strike": 25800, "rr": "PE", "ltp": 187.0, "bid": 186.6, "delta": -0.54, "gamma": 0.0011, "theta_min": -0.05, "iv": 14.7,
      "expiry": "2026-12-01"}
CE = dict(PE, rr="CE", delta=0.54)


# ── the mathematics ─────────────────────────────────────────────────────────────────────────────────────────────────
# reference values from a 20,000-path simulation with 4,000 steps (research/first_passage, 29 Nov) and from the
# reviewer's independent method-of-images integration; (a, b, sig, minutes, mu) -> (target, stop) in 100
REFERENCE = [
    ((40.0, 20.0, 8.0, 30.0, 0.0), (29.4, 62.7)),
    ((68.0, 34.0, 10.0, 30.0, -0.5), (None, 62.3)),
    ((60.0, 20.0, 8.0, 30.0, -0.2), (None, 68.7)),
    ((120.0, 90.0, 3.0, 330.0, -0.4), (0.0, 84.9)),      # version 2 said stop 40.2
    ((40.0, 90.0, 3.0, 330.0, -0.4), (None, 84.0)),      # version 2 said 53.8
    ((60.0, 70.0, 2.0, 300.0, -0.3), (0.0, 78.8)),       # version 2 said 100.0
    ((40.0, 20.0, 1.0, 30.0, -0.5), (0.0, 22.1)),        # version 2 said 0.0
    ((25.0, 90.0, 3.0, 30.0, -0.4), (None, 0.0)),        # version 2 said 14.1
    ((2.0, 60.0, 8.0, 30.0, -0.2), (95.6, None)),        # version 2 said 86.1
    ((300.0, 0.5, 8.0, 30.0, 0.0), (None, 99.1)),        # version 2 said 19.1
    ((60.0, 30.0, 0.05, 30.0, -0.09), (0.0, 0.0)),       # a frozen market: the drag covers 2.7 of 30 points
]


@pytest.mark.parametrize("case,want", REFERENCE)
def test_first_passage_matches_the_reference(case, want):
    pu, pd, pn = R.first_passage(*case)
    assert abs(pu + pd + pn - 1.0) < 1e-9 and min(pu, pd, pn) >= 0.0
    if want[0] is not None:
        assert abs(100 * pu - want[0]) < 1.0
    if want[1] is not None:
        assert abs(100 * pd - want[1]) < 1.0


def test_first_passage_limits_and_symmetry():
    pu, pd, _ = R.first_passage(30.0, 30.0, 10.0, 30.0)
    assert abs(pu - pd) < 1e-9
    slow = R.first_passage(68.0, 34.0, 5.0, 30.0)[0]
    fast = R.first_passage(68.0, 34.0, 20.0, 30.0)[0]
    assert slow < 0.02 < fast < 34.0 / 102.0 + 1e-6                 # never above the no-clock value b / (a + b)
    assert R.first_passage(68.0, 34.0, 10.0, 30.0, mu=0.5)[0] > R.first_passage(68.0, 34.0, 10.0, 30.0)[0]
    assert R.first_passage(68.0, 34.0, 10.0, 60.0)[0] > R.first_passage(68.0, 34.0, 10.0, 30.0)[0]      # more clock, more hits
    assert R.first_passage(0.0, 34.0, 10.0, 30.0) is None
    assert R.first_passage(40.0, 20.0, 1e4, 30.0)[0] == pytest.approx(1.0 / 3.0, abs=0.002)         # a wild market: b / (a + b)


def test_the_two_regimes_join_without_a_step():
    """The corridor formula and the one-barrier formula must agree where one hands over to the other."""
    for sig in (3.6, 3.7, 3.8, 3.9, 4.0):                           # spread crosses 0.25 between these
        lo, hi = R.first_passage(50.0, 30.0, sig - 0.01, 30.0, -0.05), R.first_passage(50.0, 30.0, sig + 0.01, 30.0, -0.05)
        assert abs(lo[0] - hi[0]) < 0.004 and abs(lo[1] - hi[1]) < 0.01


def test_need_points_inverts_the_delta_gamma_expansion():
    x = R.need_points(40.0, -0.54, 0.0011, True)
    assert abs(0.54 * x + 0.5 * 0.0011 * x * x - 40.0) < 1e-6
    y = R.need_points(18.0, 0.54, 0.0011, False)
    assert abs(0.54 * y - 0.5 * 0.0011 * y * y - 18.0) < 1e-6
    assert y > 18.0 / 0.54 > R.need_points(18.0, 0.54, 0.0011, True)     # gamma lengthens the way down, shortens the way up


# ── the card ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_pullback_card_is_pinned():
    """One card, every number. A change to a constant, a sign, the drag or the speed scale moves these."""
    c = R.reach(_ctx(), PE, 187.0, _Book())
    assert (c["status"], c["version"], c["kind"], c["cls"]) == (R.MATCHED, 3, "pullback", "LOWER ODDS")
    assert c["need"] == {"stop": 35.9, "10": 33.5, "20": 65.0, "30": 94.7}
    assert c["sigma_pts_root_min"] == 9.49 and c["bounce_pts"] == 1.8 and c["minutes"] == 30.0
    assert c["theta_drag_pts_min"] == 0.093 and c["speed_after"] == 0.85
    assert c["p"] == pytest.approx({"10": 43.7, "20": 13.8, "30": 3.1}, abs=0.15)
    assert c["p_stop_first"] == pytest.approx(41.4, abs=0.15) and c["p_clock"] == pytest.approx(44.8, abs=0.15)
    assert c["go_on_after_10"] == 32.0
    assert c["chips"] == [["TOUCHES +10 %", 44], ["+20 % TARGET FIRST", 14], ["-10 % STOP FIRST", 41]]
    assert "44 in 100" in c["commentary"] and "about 32 in 100 go on" in c["commentary"] and "not a forecast" in c["commentary"]


def test_a_call_gets_the_same_card_as_the_put():
    assert R.reach(_ctx(), CE, 187.0, _Book())["p"] == R.reach(_ctx(), PE, 187.0, _Book())["p"]
    assert R.reach(_ctx(), CE, 187.0, _Orb(d=1, stop=25695.0))["p"] == R.reach(_ctx(), PE, 187.0, _Orb(d=-1, stop=25905.0))["p"]


def test_the_spread_is_not_a_cost_and_a_junk_bid_changes_nothing():
    base = R.reach(_ctx(), PE, 187.0, _Book())
    for bid in (0.05, None, 250.0):
        assert R.reach(_ctx(), dict(PE, bid=bid), 187.0, _Book())["p"] == base["p"]


def test_speed_is_put_on_the_futures_scale():
    c = R.reach(_ctx(v=64.0), PE, 187.0, _Book())
    assert c["sigma_pts_root_min"] == pytest.approx(math.sqrt(64.0 * 1.25), abs=0.006)
    assert R.reach(_ctx(v=160.0), PE, 187.0, _Book())["p"]["20"] > c["p"]["20"]          # a faster market ranks higher


def test_theta_is_a_drag_and_expiry_day_carries_only_its_share():
    cheap = R.reach(_ctx(), dict(PE, theta_min=-0.01), 187.0, _Book())
    dear = R.reach(_ctx(), dict(PE, theta_min=-0.30), 187.0, _Book())
    assert cheap["need"]["20"] == dear["need"]["20"]                 # the distance is the premium's, not the rent's
    assert dear["p"]["20"] < cheap["p"]["20"] and dear["p_stop_first"] > cheap["p_stop_first"]
    assert dear["theta_drag_pts_min"] == pytest.approx(0.30 / 0.54, abs=0.001)
    exp = R.reach(_ctx(), dict(PE, theta_min=-0.30, expiry="2026-11-27"), 187.0, _Book())
    assert exp["expiry_day"] is True and exp["theta_drag_pts_min"] == pytest.approx(0.30 / 0.54 * 375 / 1440, abs=0.001)
    assert exp["status"] == R.GUIDE                                  # the history has no real expiry-day option


def test_the_clock_never_runs_past_the_flatten():
    early = R.reach(_ctx(), PE, 187.0, _Book())
    late = R.reach(_ctx(now_dt=DAY.replace(hour=14, minute=44)), PE, 187.0, _Book())
    assert late["minutes"] == 16.0 and early["minutes"] == 30.0
    assert late["p"]["20"] < early["p"]["20"] * 0.6 and late["p_stop_first"] < early["p_stop_first"]
    assert "16 minutes" in late["commentary"]
    half = R.reach(_ctx(now_dt=DAY.replace(hour=14, minute=44, second=30)), PE, 187.0, _Book())
    assert half["minutes"] == 15.5                                   # seconds count as fractions of a minute


def test_what_makes_a_card_matched_and_what_makes_it_a_guide():
    ok = lambda b, o=PE, **kw: R.reach(_ctx(**kw), o, 187.0, b)["status"]
    assert ok(_Book()) == R.MATCHED
    assert ok(_Book(prem_stop=7.0)) == R.GUIDE                       # another stop
    assert ok(_Book(prem_tgt=15.0)) == R.GUIDE                       # another target
    assert ok(_Book(max_hold_s=900)) == R.GUIDE                      # another clock
    assert ok(_Book(pb=None)) == R.GUIDE                             # not a pullback entry
    assert ok(_Book(ep="SPOT-RETEST")) == R.GUIDE                    # a stale pullback left on the book by an earlier signal
    assert ok(_Book(), dict(PE, delta=-0.70)) == R.GUIDE             # a deep strike the history did not use
    assert ok(_Book(), now_dt=None) == R.GUIDE                       # cannot tell whether it is expiry day
    assert ok(_Orb()) == R.MATCHED_SHOWN
    assert ok(_Orb(prem_hard_stop=15.0)) == R.GUIDE
    assert ok(_Orb(prem_hard_stop=config.VARIANTS["spot_orb45"]["prem_hard_stop"])) == R.GUIDE    # the live book, 10 %
    assert ok(_Orb(), dict(PE, expiry="2026-11-27")) == R.GUIDE
    assert ok(_Orb(prem_tgt=20.0, prem_stop=10.0, max_hold_s=1800)) == R.GUIDE      # a bracketed opening-range book is neither
    b = _Book()
    b.p = {"prem_hard_stop": 20.0}
    assert ok(b) == R.GUIDE and R.reach(_ctx(), PE, 187.0, b)["stop_pct"] == 20.0


def test_reach_is_unavailable_without_its_inputs_and_never_guesses():
    assert R.reach(_ctx(v=None), PE, 187.0, _Book())["status"] == "unavailable"
    assert R.reach(_ctx(), dict(PE, gamma=None), 187.0, _Book())["p"] == {}
    assert R.reach(_ctx(), dict(PE, delta=-0.99, gamma=0.0, theta_min=0.0), 187.0, _Book())["status"] == "unavailable"   # a row with no IV
    assert R.reach({"spot": 1.0}, PE, 187.0, None)["status"] == "unavailable"


def test_an_opening_range_card_is_pinned():
    c = R.reach(_ctx(), PE, 187.0, _Orb())
    assert (c["status"], c["kind"], c["cls"]) == (R.MATCHED_SHOWN, "orb", "HIGHER ODDS")
    assert c["minutes"] == 275.0 and c["speed_after"] == 0.87 and c["bounce_pts"] == 0.0
    assert c["need"]["stop"] == 75.0 and c["need"]["20"] == 65.0     # the -20 % stop (75.0) is nearer than the far edge (105)
    assert c["p"] == pytest.approx({"10": 65.9, "20": 48.3, "30": 36.4}, abs=0.2)
    assert c["p_stop_first"] == pytest.approx(50.5, abs=0.2)
    assert c["chips"][0][0] == "SHOWS +10 %" and c["chips"][2] == ["STOP BEFORE +20 %", 50]
    assert "IF HELD TO THE FLATTEN" in c["headline"] and "usually leaves earlier" in c["commentary"]


def test_opening_range_stop_and_clock_on_both_sides():
    far = R.reach(_ctx(), PE, 187.0, _Orb())
    near = R.reach(_ctx(), PE, 187.0, _Orb(stop=25825.0))            # the far edge only 25 points away: it is the stop
    assert near["need"]["stop"] == 25.0 and near["p"]["20"] < far["p"]["20"] and near["cls"] == "LOWER ODDS"
    call = R.reach(_ctx(), CE, 187.0, _Orb(d=1, stop=25775.0))       # a call's far edge is BELOW spot
    assert call["need"]["stop"] == 25.0 and call["p"] == near["p"]
    assert R.reach(_ctx(), CE, 187.0, _Orb(d=1, stop=25905.0))["kind"] == "other"       # spot already through the edge: no card for it
    late = R.reach(_ctx(now_dt=DAY.replace(hour=14, minute=30)), PE, 187.0, _Orb())
    assert late["minutes"] == 30.0 and late["p"]["20"] < far["p"]["20"]
    assert R.reach(_ctx(now_dt=None), PE, 187.0, _Orb())["status"] == R.GUIDE


def test_a_farther_target_is_never_likelier():
    for v in (2.0, 9.0, 40.0, 150.0, 600.0):
        for mins in (9, 44):
            for o in (PE, dict(PE, theta_min=-0.4), dict(PE, ltp=30.0, gamma=0.004)):
                for b in (_Book(), _Orb()):
                    c = R.reach(_ctx(v=v, now_dt=DAY.replace(hour=14, minute=mins)), o, o.get("ltp", 187.0), b)
                    assert c["p"]["10"] >= c["p"]["20"] >= c["p"]["30"] >= 0.0
                    assert abs(c["p"]["20"] + c["p_stop_first"] + c["p_clock"] - 100.0) < 0.21


def test_pullback_speed_is_recorded():
    c = R.reach(_ctx(pb={"ext_t": 925.0}), PE, 187.0, _Book())      # 35 points in 75 s = 28 points a minute
    assert c["speed"] == {"pts_per_min": 28.0, "age_s": 75.0, "cls": "FAST"}
    c = R.reach(_ctx(pb={"ext_t": 676.0}), PE, 187.0, _Book({"rng": 94.0, "f": 0.5}))     # 47 points in 324 s
    assert c["speed"]["cls"] == "SLOW" and c["speed"]["pts_per_min"] == 8.7 and "not used" in c["commentary"]


# ── on the position ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_conviction_carries_the_card_and_drops_what_contradicts_it():
    res = compute_trade_conviction(_ctx(), dict(PE, entry=187.0), _Book(), "PE pullback")
    card = res["reach"]
    assert res["probability_status"] == R.MATCHED and res["chips"] == card["chips"]
    assert (res["p_10"], res["p_20"], res["p_30"]) == (card["p"]["10"], card["p"]["20"], card["p"]["30"])
    assert res["tier"] == "LOWER-ODDS" and res["badge"] == "LOWER ODDS AT ENTRY: 14 IN 100"
    assert res["badge_class"] == "cv-scalp"                          # one colour for every class
    assert res["directive"] == "+20 % TARGET BEFORE THE STOP: 14 IN 100"
    assert res["holding_horizon"] == "30-minute clock from entry" and "no trail" in res["trail_elasticity"]
    assert res["expected_peak"] is None and "MARKET" not in res["badge"] + res["directive"]
    json.dumps(res)                                                  # it is saved on the trade
    orb = compute_trade_conviction(_ctx(), dict(PE, entry=187.0), _Orb(), "spot broke the opening range low")
    assert orb["probability_status"] == R.MATCHED_SHOWN and orb["tier"] == "HIGHER-ODDS"
    assert "IF HELD TO THE FLATTEN" in orb["directive"] and "range" in orb["trail_elasticity"]


def test_conviction_keeps_no_odds_without_market_speed():
    res = compute_trade_conviction({"spot": 25800.0, "regime": {"state": "NORMAL"}}, dict(PE, entry=187.0), _Book(), "PE pullback")
    assert res["p_20"] is None and res["probability_status"] == "uncalibrated" and res["chips"] is None


# ── the live score ──────────────────────────────────────────────────────────────────────────────────────────────────
def _trade(card, reason, best=190.0, **kw):
    return dict({"conviction": {"reach": card}, "reason": reason, "entry": 187.0, "best_prem": best}, **kw)


def test_outcome_reads_a_closed_trade_against_its_own_card():
    card, oc = R.reach(_ctx(), PE, 187.0, _Book()), R.reach(_ctx(), PE, 187.0, _Orb())
    o = R.outcome(_trade(card, "STOP (premium -10.2 %)"))
    assert o == {"kind": "pullback", "p20": card["p"]["20"], "hit20": False, "p_stop": card["p_stop_first"], "stopped": True}
    o = R.outcome(_trade(card, "TARGET (premium +20.1 %)", 226.0))
    assert o["hit20"] and not o["stopped"]
    for why in ("TIME (max hold 30 min)", "TIME (15:00 book flatten)", "STOP (futures: spot quote 9 s old)", "TAKEOVER", ""):
        o = R.outcome(_trade(card, why, 226.0))                      # best_prem never makes a bracket trade a hit
        assert not o["hit20"] and not o["stopped"]
    assert R.outcome(_trade(dict(card, version=2), "TIME")) is None  # an older card is not scored
    assert R.outcome(_trade(dict(card, status=R.GUIDE), "TARGET (premium +20.1 %)")) is None      # nor a guide
    assert R.outcome({"reason": "TIME"}) is None
    o = R.outcome(_trade(oc, "BOOK at PDL 25734.0", 224.5))          # just over +20 %
    assert o == {"kind": "orb", "p20": oc["p"]["20"], "hit20": True, "p_stop": None, "stopped": None}
    assert R.outcome(_trade(oc, "LOCK", 224.0))["hit20"] is False
    assert R.outcome(_trade(oc, "STOP (premium -20.3 %, hard stop -20 %)", None))["hit20"] is None


def test_reach_score_counts_each_live_book_once(tmp_path):
    from apex import reach_score as S
    card, oc = R.reach(_ctx(), PE, 187.0, _Book()), R.reach(_ctx(), PE, 187.0, _Orb())
    won, lost = _trade(card, "TARGET (premium +20.4 %)", 225.0), _trade(card, "STOP (premium -10.1 %)", 188.0)
    timed = _trade(card, "TIME (max hold 30 min)")
    orb = _trade(oc, "LOCK", 200.0)
    day = {"apex_edge": {"trades": [won, lost, timed, lost]},
           "edge_bracket_only": {"trades": [won, lost, timed, lost]},                     # a twin with the same trades
           "conductor": {"trades": [dict(won, src="apex_edge"), dict(lost, src="apex_edge")]},
           "spot_orb45": {"trades": [orb]}, "spot_orb45_r002": {"trades": [orb]},
           "old_book": {"trades": [{"reason": "TIME"}]}}
    (tmp_path / "2026-11-26.json").write_text(json.dumps(day), encoding="utf-8")     # fixed past days: this test
    (tmp_path / "2026-11-27.json").write_text("{ not json", encoding="utf-8")         # broke on 1 Dec when it used that date
    (tmp_path / (datetime.date.today().isoformat() + ".json")).write_text(json.dumps(day), encoding="utf-8")
    found, bad = S.collect(str(tmp_path))
    assert sorted(found) == [("apex_edge", "pullback"), ("spot_orb45", "orb")] and bad == ["2026-11-27.json"]
    assert len(found[("apex_edge", "pullback")]) == 4                # today's file is left alone
    assert len(S.collect(str(tmp_path), today=True)[0][("apex_edge", "pullback")]) == 8
    n, pred, hap, se = S.tally(found[("apex_edge", "pullback")], "p20", "hit20")
    assert (n, hap) == (4, 25.0) and pred == pytest.approx(card["p"]["20"])
    assert se == pytest.approx(math.sqrt(pred * (100 - pred) / 4))   # in points of 100, with the square root
    assert S.tally(found[("apex_edge", "pullback")], "p_stop", "stopped")[2] == 50.0
    assert S.tally(found[("spot_orb45", "orb")], "p_stop", "stopped") is None
    txt = S.report(found, bad)
    assert "apex_edge: 4 trades" in txt and "happened 1 of 4 trades (25 in 100" in txt and "happened 2 of 4 trades (50 in 100" in txt
    assert "too few to judge" in txt and "WHILE HELD" in txt and "2026-11-27.json" in txt
    assert txt.count("spot_orb45") == 1 and "stop first" not in txt.split("spot_orb45")[1]
    assert "No closed trade" in S.report(*S.collect(str(tmp_path), "2027"))
