"""28 Dec: the improvement loop (apex/conductor/rounds.py). Made-up days only; nothing is read from the data folder."""
from apex.conductor import rounds, scorecard

RND = {"name": "Round T", "from": "2027-01-04", "sessions": 10, "live": "conductor", "challengers": ["a", "b", "c"]}
DAYS = ["2027-01-%02d" % d for d in range(4, 16)]                      # twelve days; the round takes the first ten


def _day(net, trades=2):
    return {"net_rs": float(net), "trades": trades, "lost": 1, "won": 1}


def _slim(a, b, c=None):
    s = {"conductor": {d: _day(1000) for d in DAYS}, "a": {d: _day(x) for d, x in zip(DAYS, a)},
         "b": {d: _day(x) for d, x in zip(DAYS, b)}}
    if c is not None:
        s["c"] = {d: _day(x) for d, x in zip(DAYS, c)}
    s["conductor"]["2027-01-01"] = _day(99999)                         # a day before the round is never counted
    return s


def test_only_a_challenger_that_passes_every_test_is_named_and_only_at_the_end():
    steady = [2000] * 12                                                # better on every day
    one_big = [900] * 9 + [50000, 0, 0]                                 # worse on nine days, one huge day
    s = _slim(steady, one_big, [1000] * 12)
    mid = rounds.standing(RND, s, DAYS[4])
    assert (mid["done"], mid["over"], mid["passed"]) == (5, False, [])  # nothing is named before the end
    assert mid["leader"] == "a" and mid["leader_ahead_rs"] == 5000.0
    end = rounds.standing(RND, s, DAYS[-1])
    assert (end["done"], end["over"], end["last_day"]) == (10, True, DAYS[9])   # days 11 and 12 belong to no one
    a, b, c = end["rows"]
    assert a["passed"] and a["ahead_rs"] == 10000.0 and a["ahead_without_best_rs"] == 9000.0
    assert b["ahead_rs"] > 0 and not b["passed"]                        # more money, but from one day
    assert not b["tests"]["better"] and not b["tests"]["without_best"]
    assert (c["same"], c["tests"]["days"], c["passed"]) == (10, False, False)   # never differed: proves nothing
    assert end["passed"] == ["a"] and end["live_net_rs"] == 10000.0


def test_missing_days_and_more_losing_days_fail():
    more_red = [3000, -1, 3000, -1, 3000, -1, 3000, 3000, 3000, 3000, 0, 0]
    s = _slim(more_red, [2000] * 12)
    del s["b"][DAYS[3]]                                                 # a day without a journal
    a, b, c = rounds.standing(RND, s, DAYS[-1])["rows"]
    assert a["ahead_rs"] > 0 and a["losing_days"] == 3 and not a["tests"]["losing"] and not a["passed"]
    assert b["missing_days"] == 1 and all(b["tests"].values()) and not b["passed"]
    assert (c["days"], c["passed"]) == (0, False)


def test_the_register_is_sound_and_the_scorecard_prints_it():
    assert rounds.current("2026-12-28") is None and rounds.current("2026-12-29")["name"] == "Round 1"
    assert rounds.shown("2026-12-28")["name"] == "Round 1"           # printed as "not begun" the evening before
    r = rounds.ROUNDS[0]
    assert r["live"] == scorecard.LIVE and 3 <= len(r["challengers"]) <= 5 and r["live"] not in r["challengers"]
    assert len(set(r["challengers"])) == len(r["challengers"])
    for a in r["challengers"]:
        assert scorecard.book_names.name(a) != a, a                     # every challenger has a plain name
    before = scorecard._round_lines(rounds.standing(r, {}, "2026-12-29"))
    assert "Not begun yet" in "\n".join(before)
    text = "\n".join(scorecard._round_lines(rounds.standing(RND, _slim([2000] * 12, [0] * 12), DAYS[-1])))
    assert "The round is over." in text and "owner's decision" in text and "Waiting for the next round" in text
    assert scorecard._round_lines(None) == []


def test_a_challenger_that_only_loses_less_does_not_pass():
    s = _slim([-500] * 12, [0] * 12)
    for d in DAYS:
        s["conductor"][d] = _day(-1000)
    a = rounds.standing(RND, s, DAYS[-1])["rows"][0]
    assert a["ahead_rs"] == 5000.0 and a["better"] == 10 and not a["tests"]["profit"] and not a["passed"]


def test_big_trades_are_counted_beside_the_tests():
    s = _slim([2000] * 12, [0] * 12)
    s["conductor"][DAYS[0]]["rets"] = [25.0, -10.0, 20.0]
    s["a"][DAYS[1]]["rets"] = [19.9, 31.0]
    s["a"][DAYS[1]]["estimated"] = 1
    r = rounds.standing(RND, s, DAYS[-1])
    assert (r["live_runners"], r["rows"][0]["runners"], r["rows"][0]["estimated"], r["rows"][1]["runners"]) == (2, 1, 1, 0)
    assert "runners" not in r["rows"][0]["tests"]


def test_a_change_of_settings_during_the_round_is_kept_and_printed(tmp_path):
    d = str(tmp_path)
    assert rounds.stamp(d, RND, "2027-01-01", "aaa") is None             # before the round: nothing is written
    assert rounds.stamp(d, RND, DAYS[0], "aaa")["first"] == {"day": DAYS[0], "mark": "aaa"}
    assert rounds.stamp(d, RND, DAYS[1], "aaa")["changes"] == []
    assert rounds.stamp(d, RND, DAYS[2], "bbb")["changes"] == [{"day": DAYS[2], "mark": "bbb"}]
    assert rounds.stamp(d, RND, DAYS[1], "ccc")["changes"] == [{"day": DAYS[2], "mark": "bbb"}]   # an older day rewritten
    rec = rounds.stamps(d, RND)
    r = rounds.standing(RND, _slim([2000] * 12, [0] * 12), DAYS[-1], rec)
    assert r["rules_changed"] == [DAYS[2]]
    assert "settings of the round's accounts changed on " + DAYS[2] in "\n".join(scorecard._round_lines(r))
    assert isinstance(rounds.fingerprint(rounds.ROUNDS[0]), str) and rounds.fingerprint(rounds.ROUNDS[0]) == rounds.fingerprint(rounds.ROUNDS[0])


def test_the_scorecard_warns_when_no_next_round_is_registered():
    s = _slim([2000] * 12, [0] * 12)
    late = "\n".join(scorecard._round_lines(rounds.standing(RND, s, DAYS[5])))
    early = "\n".join(scorecard._round_lines(rounds.standing(RND, s, DAYS[3])))
    assert "next round is not registered" in late and "next round is not registered" not in early
