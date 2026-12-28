"""docs 183 C-04 / docs 184: the owner's AVWAP sequence on clock-aligned chart candles.

Generated inputs only. No feed, engine, order or saved data.

Run as a script (`py -3.13 tests/test_ideas184_avwap_producer.py`) it prints the
producer's own records for each scenario as JSON; tests/ideas184_levels.cjs feeds
those records to the page module, so the pair is checked end to end.
"""
import json
import os
import sys

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apex.option_swings import OptionSwings, _Day

EXP = "2026-12-29"
CE, PE = EXP+"|25000|CE", EXP+"|25000|PE"
PREV = {CE: (100., 1e6), PE: (100., 1e6)}


def feed(h, upto, price, start=0, skip=(), prev=PREV, keys=(CE, PE)):
    """One look per second, ten units traded each second, exchange average 100."""
    view = None
    for i in range(start, upto):
        if i in skip:
            continue
        samples = {key: (str(j), price(i, key), 100., 10*(i+1)) for j, key in enumerate(keys)}
        view = h.update(i+.4, EXP, 0, samples, prev)
    return view


def audit(i, key):
    """docs 183 table: put under yesterday's line from 09:52; call touches its
    line and reclaims it over 10:07-10:12, follow-through in the minute to 10:13."""
    m = i//60
    if key == PE:
        return 105. if m < 37 else 95.
    if 52 <= m < 57:
        return {52: 102., 53: 100.5, 54: 99.5, 55: 101., 56: 103.}[m]
    return 104. if m == 57 else 105. if m > 57 else 102.


def aligned(i, key):
    """Same put. The call's bounce is the 10:15-10:20 chart candle (minutes
    60-64) and the 10:20-10:21 minute follows through."""
    m = i//60
    if key == PE:
        return 105. if m < 37 else 95.
    if 60 <= m < 65:
        return {60: 102., 61: 100.5, 62: 99.5, 63: 101., 64: 103.}[m]
    return 104. if m == 65 else 105. if m > 65 else 102.


def swap(price):
    """The mirror market: the call is the premium under its line, the put bounces."""
    return lambda i, key: price(i, PE if key == CE else CE)


def reclaim(i, key):
    return 101. if key == PE and i//60 >= 66 else aligned(i, key)


def stages(view):
    return {k: view["days"][k]["stages"] for k in ("25000|CE", "25000|PE")}


def at(price, minute, **kw):
    return stages(feed(OptionSwings(), minute*60+1, price, **kw))


THIN = {i for i in range(47*60, 48*60) if i % 4 == 3} | {62*60+10, 62*60+11, 65*60+30}
HOLE = set(range(50*60, 51*60))


def scenarios():
    return dict(
        audit_1013=at(audit, 58), audit_1015=at(audit, 60), audit_1021=at(audit, 66),
        aligned_1020=at(aligned, 65), aligned_1021=at(aligned, 66), aligned_1024=at(aligned, 69),
        mirror_1021=at(swap(aligned), 66), reclaim_1022=at(reclaim, 67),
        hole_1021=at(aligned, 66, skip=HOLE), thin_1021=at(aligned, 66, skip=THIN),
        noprior_1021=at(aligned, 66, prev=None))


def test_the_audit_example_has_no_chart_candle_at_1013_and_never_gets_one_later():
    s = scenarios()
    put, call = s["audit_1013"]["25000|PE"], s["audit_1013"]["25000|CE"]
    # The rolling reading is unchanged: 21 minutes under, bounce to 10:12, follow-through seen.
    assert put["run"] == 21 and put["since"] == "09:52" and put["chart"] is False
    assert call["bounce"] == dict(t="10:12", ref="prior", follow=True, held=True, grid=False)
    # The chart reading: no 15m chart candle is inside the run, no 5m chart candle is the bounce.
    assert "c15" not in put and put["c5"] is False and call["c5"] is False
    # At 10:15 the 10:00-10:15 put chart candle has closed. It closed AFTER the 10:07 bounce began,
    # and the producer offers no chart-grid bounce for it to confirm.
    put, call = s["audit_1015"]["25000|PE"], s["audit_1015"]["25000|CE"]
    assert put["c15"] == [["10:15", 900, 60]] and put["chart"] is True
    assert call["c5"] is False and call["bounce"]["t"] in ("10:12", "10:13")
    # Six minutes on the rolling bounce has left the five-minute look-back. Nothing became a chart bounce.
    assert s["audit_1021"]["25000|CE"]["c5"] is False and s["audit_1021"]["25000|CE"]["bounce"] is False


def test_an_eligible_later_chart_bounce_is_published_with_its_looks():
    s = scenarios()
    # 10:20: the 10:15-10:20 chart candle is a bounce; its follow-through minute has not closed.
    call = s["aligned_1020"]["25000|CE"]
    assert call["c5"] == dict(t="10:20", ref="prior", follow=None, held=True, looks=300, one=None)
    # 10:21: confirmed by the next completed minute, and only then.
    put, call = s["aligned_1021"]["25000|PE"], s["aligned_1021"]["25000|CE"]
    assert call["c5"] == dict(t="10:20", ref="prior", follow=True, held=True, looks=300, one=60)
    assert put["c15"] == [["10:15", 900, 60]] and put["since"] == "09:52" and put["run"] == 29
    # Three minutes later it still stands, and the candle list is unchanged.
    assert s["aligned_1024"]["25000|CE"]["c5"]["follow"] is True
    assert s["aligned_1024"]["25000|PE"]["c15"] == [["10:15", 900, 60]]
    # The mirror market gives the mirror record, field for field.
    assert s["mirror_1021"]["25000|CE"] == put and s["mirror_1021"]["25000|PE"] == call


def test_a_reclaim_a_missing_minute_and_a_missing_line_remove_the_chart_candle():
    s = scenarios()
    put = s["reclaim_1022"]["25000|PE"]
    assert put["run"] == 0 and "c15" not in put and put["prev"] == dict(len=29, to="10:21", why="reclaimed")
    # A minute without looks inside 10:00-10:15: that chart candle is not whole, so it is not listed.
    put = s["hole_1021"]["25000|PE"]
    assert "c15" not in put and put["run"] == 15 and put["span"] == 15
    # No previous-session line: neither the run nor a chart candle under it exists.
    put, call = s["noprior_1021"]["25000|PE"], s["noprior_1021"]["25000|CE"]
    assert "run" not in put and "c15" not in put
    assert call["c5"]["ref"] == "today"


def test_looks_are_counted_and_a_thin_minute_is_still_only_a_sample():
    s = scenarios()
    put, call = s["thin_1021"]["25000|PE"], s["thin_1021"]["25000|CE"]
    # Minute 10:02 held 45 of 60 looks (the least allowed) and counts; the candle says so.
    assert put["c15"] == [["10:15", 885, 45]]
    assert call["c5"]["looks"] == 298 and call["c5"]["one"] == 59 and call["c5"]["follow"] is True


def test_chart_fields_at_a_minute_use_nothing_from_after_it():
    h = OptionSwings()
    feed(h, 66*60+1, aligned)
    then = {key: json.loads(json.dumps(h.days[key].stages(66))) for key in (CE, PE)}
    earlier = {key: json.loads(json.dumps(h.days[key].stages(65))) for key in (CE, PE)}
    # Thirty more minutes of prices, including a collapse of the call and a recovery of the put.
    feed(h, 96*60+1, lambda i, key: 90. if key == CE else 110., start=66*60+1)
    for key in (CE, PE):
        assert h.days[key].stages(66) == then[key]
        assert h.days[key].stages(65) == earlier[key]
    assert earlier[CE]["c5"]["follow"] is None and then[CE]["c5"]["follow"] is True
    # Two chart candles at most are listed, newest first, each traded in and inside the run.
    d = _Day("t")
    for i in range(0, 50*60+1):
        d.observe(i, 95., 100., 10.*(i+1), (100., 1e6))
    assert d.stages(50)["c15"] == [["10:00", 900, 60], ["09:45", 900, 60]]
    # A candle with no trade in it is not a candle.
    d = _Day("t")
    for i in range(0, 31*60+1):
        d.observe(i, 95., 100., 10.*(min(i, 899)+1), (100., 1e6))
    assert d.stages(30).get("c15") == [["09:30", 900, 60]]


if __name__ == "__main__":
    print(json.dumps(scenarios(), allow_nan=False))
