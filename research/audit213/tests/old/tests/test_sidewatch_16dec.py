"""16 Dec 2026: the side-watch panel (apex/engine/sidewatch.py): the in-the-money put and call against the AVWAP
anchored at the previous session's first candle. Display only."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex.engine import sidewatch as SW  # noqa: E402
from apex.engine.council import LiveDay  # noqa: E402

DAY, EXP = "2026-12-17", "2026-12-22"


def _file(tmp_path, call=(200.0, 1000.0, -1), put=(200.0, 1000.0, -1), asof="2026-12-16", expiry=EXP):
    p = tmp_path / "fall_levels.json"
    p.write_text(json.dumps({"version": 1, "days": {}, "next": {"asof": asof, "expiry": expiry, "levels": {},
                                                                 "avwap": {"24900|CE": list(call), "25150|PE": list(put)}}}), encoding="utf-8")
    return str(p)


def _day(n=4000, c=200.0, p=200.0):
    """forward 25,010: the ITM call is 24,900 CE (column 0), the ITM put 25,150 PE (column 1). 1,000 traded by row n."""
    D = LiveDay(DAY, EXP)
    D.col = {(24900, "CE"): 0, (25150, "PE"): 1}
    D.fwd[:n] = 25010.0
    for j, px in ((0, c), (1, p)):
        D.ltp[:n, j], D.avg[:n, j] = px, px
        D.ttq[:n, j] = 1000.0 * (np.arange(n) + 1) / n
    D.i = n - 1
    return D


def test_the_line_blends_yesterday_and_today_by_quantity(tmp_path):
    s = SW.Live(DAY, EXP, _file(tmp_path, put=(100.0, 3000.0, -1)))
    D = _day(p=200.0)
    assert abs(s.line(D, 3999, (25150, "PE")) - (100.0 * 3000 + 200.0 * 1000) / 4000) < 1e-6      # 125
    D.avg[:, 1] = np.nan
    assert s.line(D, 3999, (25150, "PE")) == 100.0                                               # nothing traded yet today
    assert s.line(D, 3999, (25000, "PE")) is None


def test_bearish_day_says_stay_away_from_calls(tmp_path):
    s = SW.Live(DAY, EXP, _file(tmp_path))
    D = _day(c=150.0, p=260.0)                              # the call under its line, the put over it, all morning
    v = s.minute(D, 899)                                    # the first 15-minute candle has closed
    assert v["ok"] and v["calls"] == "away" and v["puts"] == "clear" and v["t"] == "09:30"
    assert v["put"]["word"] == "above" and v["put"]["since"] == "09:30" and v["put"]["gap_pct"] > 0
    assert v["call"]["word"] == "below" and v["call"]["strike"] == 24900 and v["put"]["strike"] == 25150
    json.dumps(v)


def test_a_candle_that_touches_the_line_changes_nothing_and_yesterday_is_carried_in(tmp_path):
    s = SW.Live(DAY, EXP, _file(tmp_path, call=(200.0, 1000.0, 1), put=(200.0, 1000.0, 0)))
    D = _day()                                              # every price on its line: no whole candle either side
    v = s.minute(D, 1799)
    assert v["calls"] == "clear" and v["puts"] == "away" and v["call"]["since"] == "16 Dec"
    s2 = SW.Live(DAY, EXP, _file(tmp_path))                 # nothing carried in, nothing decided today
    v = s2.minute(D, 1799)
    assert v["calls"] == "unsettled" and v["puts"] == "unsettled" and v["put"]["since"] is None
    D.ltp[900:1800, 1] = 260.0                              # the put's second candle wholly above
    D.ltp[1000, 1] = 150.0                                  # ... but for one print under the line
    assert SW.Live(DAY, EXP, _file(tmp_path)).minute(D, 1799)["calls"] == "unsettled"
    D.ltp[1000, 1] = 260.0
    assert SW.Live(DAY, EXP, _file(tmp_path)).minute(D, 1799)["calls"] == "away"                 # also after a restart: rebuilt from the rows


def test_the_nearest_strike_with_yesterdays_figures_stands_in(tmp_path):
    s = SW.Live(DAY, EXP, _file(tmp_path))
    D = _day(c=150.0, p=260.0)
    D.fwd[:] = 24810.0                                      # the forward fell: the ITM call asked for is now 24,700 CE
    v = s.minute(D, 899)
    assert v["call"]["want"] == 24700 and v["call"]["strike"] == 24900 and v["call"]["word"] == "below"
    assert v["put"]["want"] == 24950 and v["put"]["strike"] == 25150 and v["calls"] == "away"


def test_no_reading_is_said_plainly(tmp_path):
    D = _day()
    assert SW.Live(DAY, EXP, str(tmp_path / "none.json")).minute(D, 100) == {
        "day": DAY, "expiry": EXP, "t": "09:16", "asof": None, "ok": False, "why": "no nightly fall-levels file"}
    assert "expiry 2026-12-29" in SW.Live(DAY, EXP, _file(tmp_path, expiry="2026-12-29")).minute(D, 100)["why"]
    assert "nightly file stops at 2026-12-16" in SW.Live("2026-12-23", EXP, _file(tmp_path)).minute(D, 100)["why"]
    D.fwd[:] = np.nan
    assert SW.Live(DAY, EXP, _file(tmp_path)).minute(D, 100)["why"] == "no forward yet"
    assert SW.verdict(1, 1) == "away" and SW.verdict(0, 0) == "away" and SW.verdict(0, 1) == "clear" and SW.verdict(-1, 1) == "unsettled"


def test_a_minute_is_cheap_even_when_it_catches_up_a_whole_day(tmp_path):
    D = _day(n=22500)
    s = SW.Live(DAY, EXP, _file(tmp_path))
    t = time.perf_counter()
    s.minute(D, 22499)                                      # 25 candles at once, as after a restart
    first = time.perf_counter() - t
    t = time.perf_counter()
    for i in range(22400, 22500):
        s.minute(D, i)
    assert first < 0.05 and (time.perf_counter() - t) / 100 < 0.002


def test_figures_from_an_older_session_give_no_reading(tmp_path):
    """17 Dec: a nightly that did not run left figures up to four days old on the screen as "yesterday's"."""
    s = SW.Live(DAY, EXP, _file(tmp_path, asof="2026-12-15"))
    v = s.minute(_day(), 3999)
    assert v["ok"] is False and "session before 2026-12-17 is 2026-12-16" in v["why"]
    assert SW.Live("2026-12-21", EXP, _file(tmp_path, asof="2026-12-18")).why is None            # Friday's figures on Monday


def test_a_restart_reads_todays_states_back_and_half_a_candle_sets_nothing(tmp_path):
    """17 Dec: a restarted engine has no rows from before the restart. The states used to fall back to yesterday's,
    and the candle cut by the restart was judged on the few seconds left of it."""
    p = _file(tmp_path, call=(200.0, 1000.0, 1), put=(200.0, 1000.0, 0))       # yesterday: call above, put below (bullish)
    D = _day(n=3000, c=150.0, p=260.0)                                         # today turned: call under, put over its line
    a = SW.Live(DAY, EXP, p)
    v = a.minute(D, 2999)                                                      # three candles judged before the engine died
    assert (v["calls"], v["puts"], v["call"]["since"], v["state"]["done"]) == ("away", "clear", "09:30", 2)
    v = json.loads(json.dumps(v))                                              # as the engine's file holds it

    R = LiveDay(DAY, EXP)                                                      # the restarted engine: rows from 3,300 only
    R.col = dict(D.col)
    R.fwd[3300:5400] = 25010.0
    for j, px in ((0, 260.0), (1, 150.0)):                                     # ... and for those seconds the prices sit the other way
        R.ltp[3300:5400, j], R.avg[3300:5400, j], R.ttq[3300:5400, j] = px, D.avg[2999, j], 1000.0
    b = SW.Live(DAY, EXP, p)
    assert b.restore(v) is True
    w = b.minute(R, 3599)                                                      # candle 3 (rows 2700-3599) was cut by the restart
    assert (w["calls"], w["puts"], w["missed"], w["call"]["since"]) == ("away", "clear", 1, "09:30")
    w = b.minute(R, 4499)                                                      # candle 4 was watched whole: it may turn the state
    assert (w["calls"], w["puts"], w["call"]["since"], w["missed"]) == ("clear", "away", "10:30", 1)

    c = SW.Live(DAY, EXP, p)                                                   # no file to read back: yesterday's states, and the
    w = c.minute(R, 3599)                                                      # cut candle still sets nothing
    assert (w["calls"], w["puts"], w["missed"], w["call"]["since"]) == ("clear", "away", 4, "16 Dec")
    assert c.restore({"day": "2026-12-16", "expiry": EXP, "state": v["state"]}) is False         # another day's file
    assert c.restore({"day": DAY, "expiry": EXP}) is False and c.restore(None) is False and c.restore({"day": DAY, "expiry": EXP, "state": {"done": 99, "st": {}}}) is False

