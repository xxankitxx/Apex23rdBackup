"""16 Dec 2026: the mem_brk shadow book (apex/engine/council/mem_brk.py) and its nightly level file
(research/conductor/fall_levels.py): the owner's memory break, first five minutes only, one trade a day."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex import config  # noqa: E402
from apex.engine import conductor as cond, learning, voice  # noqa: E402
from apex.engine.council import LiveDay, mem_brk  # noqa: E402

DAY, EXP = "2026-12-17", "2026-12-22"


def _file(tmp_path, levels=None, asof="2026-12-16", expiry=EXP, days=None):
    lv = {"25000|CE": {"H": 150.0, "vf": 1000.0, "fall": 0.40}, "24950|CE": {"H": 180.0, "vf": 1000.0, "fall": 0.35},
          "25100|CE": {"H": 100.0, "vf": 1000.0, "fall": 0.45}, "25000|PE": {"H": 150.0, "vf": 1000.0, "fall": 0.33}}
    p = tmp_path / "fall_levels.json"
    p.write_text(json.dumps({"version": 1, "days": days or {}, "next": {"asof": asof, "expiry": expiry, "levels": lv if levels is None else levels}}), encoding="utf-8")
    return str(p)


def _day(n=4000):
    """Every contract sits under its top; volume is 6,000 a minute (6 x the fall's)."""
    D = LiveDay(DAY, EXP)
    for j, (k, rr, px, dl) in enumerate(((25000, "CE", 140.0, 0.52), (24950, "CE", 170.0, 0.60), (25100, "CE", 90.0, 0.35), (25000, "PE", 140.0, -0.50))):
        D.col[(k, rr)] = j
        D.ltp[:n, j], D.bid[:n, j], D.ask[:n, j], D.delta[:n, j] = px, px - 0.25, px + 0.25, dl
        D.ttq[:n, j] = 100.0 * (np.arange(n) + 1)
    return D


def _run(D, path, upto=400, cls=None, fill=True):
    """fill=True: the adapter buys what the book asks for (it then steps the book with the position, as live);
    fill=False: the adapter turns every BUY down (stale quote, its own delta reading, a blackout)."""
    class S(cls or mem_brk.Strategy):
        PATH = path
    s, out, pos = S(), [], None
    for i in range(upto):
        a = s.on_second(i, D, pos)
        if a:
            out.append((i, a))
            if a[0] == "BUY" and fill:
                j = D.col[(a[1], a[2])]
                pos = {"j": j, "entry": float(D.ask[i, j]), "i_in": i + 1, "peak_bid": float(D.bid[i, j]), "st": {}}
            elif a[0] == "SELL":
                pos = None
    return s, out


def test_registered_as_a_shadow_book_in_no_pool():
    names = list(config.VARIANTS)
    assert config.VARIANTS["mem_brk"] == dict(config.VARIANTS["noise_brk"], council="mem_brk") and names[-1] == "noise_brk"
    assert "mem_brk" in learning.SHADOW_BOOKS and config.validate() == []
    assert "mem_brk" not in [m["book"] for m in cond.Conductor(DAY, names, log_dir="").members]
    assert "mem_brk" not in cond.account_books(DAY)
    assert voice.book_words("mem_brk")["name"] == "Option climbs back over yesterday's fall"


def test_levels_are_read_only_when_fresh_and_for_todays_weekly(tmp_path):
    lv, why = mem_brk.levels_for(DAY, EXP, _file(tmp_path))
    assert why is None and lv[(25000, "CE")] == {"H": 150.0, "vf": 1000.0, "fall": 0.40} and len(lv) == 4
    assert mem_brk.levels_for(DAY, "2026-12-29", _file(tmp_path))[0] is None                    # another week's contracts
    assert mem_brk.levels_for("2026-12-16", EXP, _file(tmp_path))[0] is None                    # made after that very day
    assert mem_brk.levels_for(DAY, EXP, str(tmp_path / "missing.json")) == (None, "no nightly fall-levels file")
    bad = tmp_path / "bad.json"; bad.write_text("[1, 2]", encoding="utf-8")
    assert mem_brk.levels_for(DAY, EXP, str(bad))[0] is None                                    # not the file's shape: no crash
    assert mem_brk.levels_for(DAY, EXP, _file(tmp_path, levels={}))[1] == "no contract fell 30 % in the session before"
    past = {DAY: {"asof": "2026-12-16", "expiry": EXP, "levels": {"25000|PE": {"H": 99.0, "vf": 5.0, "fall": 0.5}}}}
    assert list(mem_brk.levels_for(DAY, EXP, _file(tmp_path, days=past))[0]) == [(25000, "PE")]  # a replay reads its own day


def test_buys_the_triggered_contract_nearest_the_money_at_a_minute_close(tmp_path):
    D = _day()
    D.ltp[100:, 0], D.ltp[100:, 1], D.ltp[100:, 2] = 151.0, 181.0, 101.0       # three calls over their tops from row 100
    s, out = _run(D, _file(tmp_path))
    assert len(out) == 1 and out[0][0] == 119                                  # the close of the second minute, not row 100
    assert out[0][1][:3] == ("BUY", 25000, "CE") and "volume 6.0x" in out[0][1][3] and "3 contracts" in out[0][1][3]
    assert s.done and s.log[0][:3] == (119, "CE", 25000) and "3 contracts" in s.log[0][3]   # delta 0.52 beats 0.60; 0.35 cannot be bought


def test_no_trade_on_thin_volume_after_five_minutes_on_a_tie_or_without_delta(tmp_path):
    p = _file(tmp_path)
    D = _day(); D.ltp[100:, 0] = 151.0; D.ttq[:, 0] = 60.0 * (np.arange(D.ttq.shape[0]) + 1)      # 3,600 a minute: 3.6 x
    assert _run(D, p)[1] == []
    D = _day(); D.ltp[300:, 0] = 151.0                                          # over the top only from 09:20:00
    assert _run(D, p, upto=2000)[1] == []
    D = _day(); D.ltp[100:, 0] = 151.0; D.ltp[100:, 3] = 151.0                  # one call and one put: a tie
    s, out = _run(D, p, upto=130)
    assert out == [] and s.log[0][3].startswith("tie: 1 calls and 1 puts") and not s.done   # it may still trade at a later close
    D = _day(); D.ltp[100:, 2] = 101.0                                          # only the out-of-the-money call
    s, out = _run(D, p)
    assert out == [] and "none with delta 0.50 or more" in s.log[0][3]
    assert _run(_day(), str(tmp_path / "none.json"))[0].why == "no nightly fall-levels file"


def test_a_skipped_close_second_is_read_up_to_five_seconds_late(tmp_path):
    D = _day(); D.ltp[100:, 0] = 151.0

    class S(mem_brk.Strategy):
        PATH = _file(tmp_path)
    s = S()
    assert all(s.on_second(i, D, None) is None for i in list(range(119)) + [])
    assert s.on_second(122, D, None)[:3] == ("BUY", 25000, "CE")                # row 119 never came
    s = S()
    assert s.on_second(118, D, None) is None and s.on_second(130, D, None) is None and s.on_second(179, D, None)[0] == "BUY"


def test_exit_stop_lock_and_clock(tmp_path):
    D = _day()

    class S(mem_brk.Strategy):
        PATH = _file(tmp_path)
    s = S()
    pos = {"j": 0, "entry": 150.0, "i_in": 120, "peak_bid": 150.0, "st": {}}
    D.bid[:, 0] = 140.0
    assert s.on_second(200, D, pos) is None and s.done                          # -6.7 %: held; holding marks the day done
    D.bid[201, 0] = 135.0
    assert s.on_second(201, D, pos)[1].startswith("MEMORY BREAK stop")
    D.bid[:, 0] = 168.0
    pos["peak_bid"] = 172.0                                                     # +14.7 % at best: not armed
    assert s.on_second(300, D, pos) is None
    pos["peak_bid"] = 173.0                                                     # +15.3 %: armed, the bid is still over +10 %
    assert s.on_second(301, D, pos) is None and s._floor(150.0, 0.153, False) == (165.0, "LOCK +10 %")
    D.bid[302, 0] = 165.0
    assert s.on_second(302, D, pos)[1].startswith("MEMORY BREAK lock")
    assert s.on_second(120 + 3599, D, pos) is None and s.on_second(120 + 3600, D, pos) == ("SELL", "MEMORY BREAK time: 60 minutes")
    assert s.on_second(400, D, None) is None                                    # one trade a day


def test_levels_must_come_from_the_trading_day_just_before(tmp_path):
    """17 Dec: a nightly that did not run left levels up to four days old in use: another session's fall."""
    assert mem_brk.prev_session("2026-12-17") == "2026-12-16" and mem_brk.prev_session("2026-12-21") == "2026-12-18"   # a weekend
    assert mem_brk.prev_session("2026-12-28") == "2026-12-24" and mem_brk.prev_session("junk") is None                # Christmas, a Friday
    lv, why = mem_brk.levels_for(DAY, EXP, _file(tmp_path, asof="2026-12-15"))                   # the nightly missed one evening
    assert lv is None and "stops at 2026-12-15" in why and "session before 2026-12-17 is 2026-12-16" in why
    assert mem_brk.levels_for("2026-12-21", EXP, _file(tmp_path, asof="2026-12-18"))[1] is None  # Friday's levels on Monday
    assert mem_brk.levels_for("2026-12-23", EXP, _file(tmp_path))[0] is None                     # a week old
    gap = {DAY: {"asof": "2026-12-14", "expiry": EXP, "levels": {"25000|PE": {"H": 99.0, "vf": 5.0, "fall": 0.5}}}}
    assert mem_brk.levels_for(DAY, EXP, _file(tmp_path, days=gap))[0] is None                    # a recorded day whose eve has no tape
    assert _run(_day(), _file(tmp_path, asof="2026-12-15"))[1] == []                             # and the book stays out


def test_a_signal_the_adapter_turns_down_does_not_use_up_the_day(tmp_path):
    """17 Dec: the book marked its one trade done when it ASKED to buy. The adapter can refuse (stale quote, its own
    delta reading, a blackout) or the fill can lapse; the day was then lost without a word."""
    D = _day(); D.ltp[100:, 0], D.ltp[100:, 1] = 151.0, 181.0
    s, out = _run(D, _file(tmp_path), upto=350, fill=False)
    assert [i for i, _ in out] == [119, 179, 239, 299] and not s.done            # asks again at each close up to 09:20
    assert any("was not filled" in n[3] for n in s.log)
    s, out = _run(D, _file(tmp_path), upto=2000, fill=False)
    assert len(out) == 4 and s.done                                              # never after 09:20
    s, out = _run(D, _file(tmp_path))                                            # bought at the first signal: one trade
    assert [i for i, _ in out] == [119] and s.done


def test_one_trade_a_day_holds_across_a_restart(tmp_path):
    """17 Dec: a restarted engine makes a new Strategy. If the book has already bought and sold today, the adapter
    says so (Strategy.ONE_A_DAY / traded_today) and the book does not buy a second time."""
    from types import SimpleNamespace
    from apex.engine import council
    D = _day(); D.ltp[100:, 0], D.ltp[100:, 1] = 151.0, 181.0

    class S(mem_brk.Strategy):
        PATH = _file(tmp_path)
    s = S(); s.traded_today = True
    assert all(s.on_second(i, D, None) is None for i in range(400))
    council._DAYS.clear()
    ad = council.Adapter("mem_brk", DAY, EXP)
    ad.strat.PATH = S.PATH
    book = SimpleNamespace(name="mem_brk", pos=None, trades=[{"ret_pct": -10.0}], ctl={}, p={})
    eng = SimpleNamespace(fwd=None, _fwd_t=None, fut_id=None, m=None, greek={})
    assert ad.step(eng, book, {"now_s": ad.D.t_open + 30, "by_key": {}, "w0": EXP, "options": []}) is False
    assert ad.strat.traded_today is True
    council._DAYS.clear()


def test_a_quiet_morning_and_a_late_start_are_said_once(tmp_path):
    s, out = _run(_day(), _file(tmp_path), upto=700)
    assert out == [] and [n[3] for n in s.log] == ["no contract closed a minute over its fall top on 5 x volume by 09:20; no trade today"]

    class S(mem_brk.Strategy):
        PATH = _file(tmp_path)
    s = S()
    assert s.on_second(5000, _day(6000), None) is None and s.log[0][3] == "the engine started after 09:20; no trade today"


def test_the_nightly_script_never_takes_the_day_for_its_output_path(tmp_path, monkeypatch):
    """17 Dec: research/nightly_all.py passes the day as the last argument; the first version wrote the levels into a
    file NAMED after the day and left data/learning/fall_levels.json as it was."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "conductor"))
    import fall_levels as FL
    import research.nightly_all as NA
    seen = []
    monkeypatch.setattr(FL, "build", lambda out=None: seen.append(out) or {"days": {}, "next": {"asof": "2026-12-16", "expiry": EXP, "levels": {}}})
    assert FL.main(["2026-12-16"]) == 0 and seen == [None]                        # the live file, not "2026-12-16"
    assert FL.main([str(tmp_path / "x.json"), "2026-12-16"]) == 0 and seen[1].endswith("x.json")
    monkeypatch.setattr(FL, "build", lambda out=None: {"days": {}, "next": None})
    assert FL.main([]) == 1                                                       # no block for tomorrow: the nightly shows a failure
    step = [s for s in NA.STEPS if s[0] == "fall_levels"][0]
    names = [s[0] for s in NA.STEPS]
    assert names.index("opt_extract") < names.index("fall_levels") and step[4] == ("research/itm5dec/out/opt_{day}.npz",)


def test_a_second_of_the_book_costs_next_to_nothing(tmp_path):
    D = _day()

    class S(mem_brk.Strategy):
        PATH = _file(tmp_path)
    s = S()
    t = time.perf_counter()
    for i in range(20000):
        s.on_second(i, D, None)
    assert (time.perf_counter() - t) / 20000 < 50e-6                            # under 50 microseconds a second


def test_nightly_levels_from_a_session_file(tmp_path):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "conductor"))
    import fall_levels as FLV
    n = 22501
    ltp = np.full((n, 2, 2), 100.0, dtype=np.float32)
    ttq = np.zeros((n, 2, 2))
    ltp[:, 0, 0] = 200.0
    ltp[3600:, 0, 0] = np.maximum(200.0 - 0.05 * np.arange(n - 3600), 120.0)    # 200 -> 120 (-40 %) by row 5200, then flat
    ttq[:, 0, 0] = 10.0 * np.arange(n)                                           # 600 a minute all day
    ltp[:, 1, 1] = 200.0
    ltp[3600:9000, 1, 1] = 120.0                                                 # fell 40 % and came back to its top: no level
    for d, exp in (("2026-12-14", "2026-12-15"), ("2026-12-15", "2026-12-15")):
        np.savez_compressed(tmp_path / f"opt_{d}.npz", K=np.array([25000, 25050]), expiry=exp, t_open=0.0, ltp=ltp, ttq=ttq, bid=ltp, ask=ltp)
    np.savez_compressed(tmp_path / "optnext_2026-12-15.npz", K=np.array([25000, 25050]), expiry="2026-12-22", t_open=0.0, ltp=ltp, ttq=ttq)
    out = str(tmp_path / "out" / "fall_levels.json")
    rec = FLV.build(out, src=str(tmp_path), extract=False)
    assert json.load(open(out, encoding="utf-8")) == rec and list(rec["days"]) == ["2026-12-15"]
    a = rec["days"]["2026-12-15"]
    assert a["asof"] == "2026-12-14" and a["expiry"] == "2026-12-15" and list(a["levels"]) == ["25000|CE"]
    assert a["levels"]["25000|CE"]["H"] == 200.0 and abs(a["levels"]["25000|CE"]["fall"] - 0.40) < 0.002 and abs(a["levels"]["25000|CE"]["vf"] - 600.0) < 15.0
    assert rec["next"]["asof"] == "2026-12-15" and rec["next"]["expiry"] == "2026-12-22"     # after an expiry day: next week's contracts
    lv, why = mem_brk.levels_for("2026-12-16", "2026-12-22", out)
    assert why is None and list(lv) == [(25000, "CE")]
    os.remove(tmp_path / "optnext_2026-12-15.npz")
    assert FLV.build(out, src=str(tmp_path), extract=False)["next"] is None                  # never the expired week's levels
