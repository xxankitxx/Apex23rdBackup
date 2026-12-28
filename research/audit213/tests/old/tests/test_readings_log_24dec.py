"""23 Dec: one line a minute with both sides' readings (apex/readings_log.py)."""
import json
import os
from datetime import datetime

from apex import config, readings_log as RL

NOW = datetime(2026, 12, 24, 10, 5, 7, tzinfo=config.now_ist().tzinfo)
STATE = {"now": "2026-12-24 10:05:07", "mode": "live", "published_s": 1.5, "spot": 25400.0, "fut": 25480.0, "vix": 14.0,
         "w0": "2026-12-29", "voice": {"now": {"score": 2, "side": "CE", "readings": [{"key": "band", "dir": 0}]}},
         "forecast": {"ready": True, "rows": [
             {"strike": 25400.0, "side": "CE", "tag": "exe", "ask": 180.0, "up": .3, "down": .2, "edge": .1},
             {"strike": 25300.0, "side": "CE", "tag": "held", "up": .9, "down": .1},
             {"strike": 25450.0, "side": "PE", "tag": "exe", "ask": 182.0, "up": .2, "down": float("nan"), "edge": None}]}}


def put(folder, name, d, age=0):
    p = folder / f"{name}.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    os.utime(p, (NOW.timestamp() - age,) * 2)


def test_both_sides_and_missing_is_null_not_zero(tmp_path):
    r = RL.line(STATE, tmp_path, "", NOW.timestamp())
    assert r["forecast"]["CE"]["up"] == .3 and r["forecast"]["PE"]["strike"] == 25450.0 and r["forecast"]["PE"]["down"] is None
    assert r["now"] == {"score": 2, "side": "CE", "readings": [["band", 0]]}
    assert r["watch"] is None and r["premium"] is None and r["lab"] is None and r["held"] is None


def test_side_files_only_when_fresh_and_todays(tmp_path):
    day = "2026-12-24"
    put(tmp_path, "side_watch", {"ok": True, "day": day, "calls": "clear", "puts": "away"})
    put(tmp_path, "premium_hold", {"ok": True, "day": day, "events": [{"side": "CE", "active": True}, {"side": "PE", "active": False}]})
    r = RL.line(STATE, tmp_path, "", NOW.timestamp())
    assert r["watch"] == {"CE": "clear", "PE": "away"} and r["premium"] == {"CE": 1, "PE": 0}
    put(tmp_path, "side_watch", {"ok": True, "day": day, "calls": "clear"}, age=400)
    put(tmp_path, "premium_hold", {"ok": True, "day": "2026-12-23", "events": []})
    r = RL.line(STATE, tmp_path, "", NOW.timestamp())
    assert r["watch"] is None and r["premium"] is None
    (tmp_path / "side_watch.json").write_text("{half", encoding="utf-8")
    assert RL.line(STATE, tmp_path, "", NOW.timestamp())["watch"] is None


def test_one_line_a_minute_in_market_hours_and_never_raises(tmp_path):
    said = []
    w = RL.ReadingsLog(folder=tmp_path, out=str(tmp_path), log=lambda *a: said.append(a))
    data = json.dumps(STATE).encode()
    assert w.offer(data, NOW) and not w.offer(data, NOW.replace(second=50))
    assert w.offer(data, NOW.replace(minute=6)) and not w.offer(data, NOW.replace(hour=16))
    lines = (tmp_path / "readings_2026-12-24.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["v"] for x in lines] == [1, 1]
    assert not w.offer(b"not json", NOW.replace(minute=7)) and not w.offer(b"[]", NOW.replace(minute=8))
    assert len(said) == 1                       # said once, not every minute


def test_nothing_on_a_holiday_in_a_simulation_or_from_another_day(tmp_path):
    w = RL.ReadingsLog(folder=tmp_path, out=str(tmp_path))
    d = json.dumps(STATE).encode()
    assert not w.offer(json.dumps(dict(STATE, now="2026-12-25 10:05:07")).encode(), NOW.replace(day=25))
    assert not w.offer(json.dumps(dict(STATE, mode="sim")).encode(), NOW)
    assert not w.offer(d, datetime(2026, 12, 28, 10, 5, tzinfo=NOW.tzinfo))
    assert not list(tmp_path.glob("readings_*"))
