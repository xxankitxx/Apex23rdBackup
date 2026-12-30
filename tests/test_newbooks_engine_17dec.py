"""17 Dec 2026: the memory-break shadow book and the side-watch panel inside the WHOLE engine (they had only been run
as classes): the book reads its nightly levels, buys at the first minute close, is stopped, and does not buy a second
time; the panel's feed writes its file, clears another day's reading and reads today's states back after a restart."""
import json
import os
from datetime import datetime

import pytest

from apex import config, engine_main
from apex.engine import indpanel as ipm
from apex.engine import sidewatch
from apex.engine.council import mem_brk

DAY, EXP = "2026-12-17", "2026-12-22"


@pytest.fixture
def rig(monkeypatch, tmp_path):
    from tests import test_wp2
    monkeypatch.setattr(test_wp2, "EXP", EXP)
    lv = {"version": 1, "days": {}, "next": {
        "asof": "2026-12-16", "expiry": EXP,
        "levels": {"25200|CE": {"H": 20.0, "vf": 1000.0, "fall": 0.40}, "25250|CE": {"H": 20.0, "vf": 1000.0, "fall": 0.35}},
        "avwap": {f"{k}|{rr}": [150.0, 50000.0, -1] for k in test_wp2.STRIKES for rr in ("CE", "PE")}}}
    p = tmp_path / "fall_levels.json"
    p.write_text(json.dumps(lv), encoding="utf-8")
    monkeypatch.setattr(mem_brk, "PATH", str(p))
    monkeypatch.setattr(sidewatch, "PATH", str(p))
    monkeypatch.setattr(ipm, "LIVE_DIR", str(tmp_path / "live"))          # never the dashboard's own folder
    lines = []
    monkeypatch.setattr(engine_main, "log", lambda x, *a, **k: lines.append(str(x)))
    r = test_wp2.Rig("nb17", DAY)
    r.now = datetime.fromisoformat(f"{DAY}T09:14:30").replace(tzinfo=config.IST).timestamp()
    r.lines = lines
    try:
        yield r
    finally:
        r.close()


def _to(rig, hhmmss, F):
    t = datetime.fromisoformat(f"{DAY}T{hhmmss}").replace(tzinfo=config.IST).timestamp()
    rig.step(F, max(0, int(round((t - rig.now) / 0.1))))


def test_mem_brk_reads_its_levels_buys_at_the_first_minute_close_and_is_stopped(rig):
    rig.warm(25300.0)                                                      # both calls in the money and over their tops
    eng = rig.eng
    assert "mem_brk" in eng.books
    _to(rig, "09:15:58", 25300.0)
    b = eng.books["mem_brk"]
    assert b.pos is None and not b.trades                                  # never before the minute has closed
    _to(rig, "09:16:03", 25300.0)
    assert b.pos is not None, [x for x in rig.lines if "mem_brk" in x][-3:]
    assert b.pos["rr"] == "CE" and b.pos["strike"] == 25250 and "MEMORY BREAK CE" in b.pos["why"]     # nearest the money with delta >= 0.5
    assert any("mem_brk: 2 contracts" in x for x in rig.lines) and any("signal 25250 CE" in x for x in rig.lines)
    assert b.pos["rules"]["sl_pct"] == 10.0                                # the dashboard's rule band is the book's own
    _to(rig, "09:17:30", 25255.0)                                          # the call loses over 10 %
    assert b.pos is None and len(b.trades) == 1, b.pos
    assert any("MEMORY BREAK stop" in str(v) for v in dict(b.trades[0]).values()) and b.trades[0]["ret_pct"] < -9.0
    _to(rig, "09:18:05", 25330.0)                                          # over the top again at the next close: one trade a day
    assert b.pos is None and len(b.trades) == 1
    # a restart: a new adapter and a new Strategy, the saved book says it has traded
    from apex.engine import council
    ad = council.Adapter("mem_brk", DAY, EXP)
    assert ad.strat.traded_today is False
    ad.step(eng, b, dict(eng.ctx, now_s=eng.ctx["now_s"] + 1.0))
    assert ad.strat.traded_today is True


def test_side_watch_feed_writes_clears_and_reads_back(rig, tmp_path):
    rig.warm(25225.0)
    eng = rig.eng
    from apex.engine import council
    path = os.path.join(ipm.LIVE_DIR, ipm.live_name("side_watch"))
    os.makedirs(ipm.LIVE_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:                           # yesterday's reading left on the screen
        json.dump({"day": "2026-12-16", "expiry": EXP, "ok": True, "calls": "away", "puts": "clear", "made": 1.0}, f)
    _to(rig, "09:15:10", 25225.0)
    L = council._DAYS[(DAY, EXP)]
    eng._sidewatch_feed(eng.ctx["now_s"], L, True)                         # before the first minute has closed
    v = json.load(open(path, encoding="utf-8"))
    assert v["day"] == DAY and v["ok"] is False and "first minute" in v["why"]
    _to(rig, "09:31:05", 25225.0)
    eng._sidewatch_feed(eng.ctx["now_s"], L, True)
    v = json.load(open(path, encoding="utf-8"))
    assert v["day"] == DAY and v["ok"] is True and v["t"] == "09:31" and v["state"]["done"] == 0 and v["missed"] == 0
    assert v["calls"] in ("away", "clear", "unsettled") and v["call"]["side"] == "CE" and v["put"]["side"] == "PE"
    assert not any("side-watch panel" in x and "not being renewed" in x for x in rig.lines) and eng.sidewatch.err is None
    # a restart: the new engine object reads today's states back from the file it wrote
    eng.sidewatch.st[(25200, "CE")], eng.sidewatch.since[(25200, "CE")] = 0, 0
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(eng.sidewatch.v, state=eng.sidewatch.saved(), made=2.0), f)
    eng.sidewatch = None
    eng._sidewatch_feed(eng.ctx["now_s"] + 60.0, L, True)
    assert eng.sidewatch.st[(25200, "CE")] == 0 and eng.sidewatch.since[(25200, "CE")] == 0
    assert any("read back after the restart" in x for x in rig.lines)


def test_memory_break_panel_is_written_by_the_whole_engine(rig, tmp_path, monkeypatch):
    """30 Dec: both books reach the panel's file with their state; a replay never touches the record across days."""
    from apex.engine import council, mempanel
    monkeypatch.setattr(mempanel, "RECORD", str(tmp_path / "memory_record.json"))
    council._DAYS.clear()                                                  # the tests above filled this same day's shared table
    rig.warm(25300.0)
    eng = rig.eng
    assert "mem_day" in eng.books
    _to(rig, "09:16:03", 25300.0)
    L = council.shared_day(DAY, EXP)
    eng._mb_m, eng._mb_busy = -1, False
    eng._memory_feed(rig.now, L, True)
    for _ in range(100):
        if not eng._mb_busy:
            break
        __import__("time").sleep(0.02)
    v = json.load(open(os.path.join(ipm.LIVE_DIR, ipm.live_name("memory_break")), encoding="utf-8"))
    b = {r["book"]: r for r in v["books"]}
    book = eng.books["mem_brk"]                                            # "done" when the first test's trade was read back
    assert bool(book.pos) != bool(book.trades)
    assert v["day"] == DAY and b["mem_brk"]["state"] == ("holding" if book.pos else "done") and b["mem_day"]["state"] in ("armed", "none", "holding")
    assert any(x.startswith("mem_day: 2 unbroken falls") for x in rig.lines)
