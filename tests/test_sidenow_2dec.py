"""2 Dec 2026: the "which side now" reading (apex/engine/sidenow.py) and what the voice card says with it."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex.engine import sidenow, voice  # noqa: E402

BAND = {"prof": [0.002] * 375, "pc": 25000.0}


def _fwd(n=6000):
    f = np.full(n, 25000.0)
    f[3000:] = 25000.0 - np.minimum(np.arange(n - 3000) * 0.1, 150.0)      # a steady 150-point fall from 10:05
    return f


def test_four_readings_and_the_side_they_give():
    f = _fwd()
    r = sidenow.read(2000, f, BAND)                                        # flat, before 10:00
    assert r["score"] == 0 and r["side"] is None and [x["key"] for x in r["readings"]] == ["band", "range", "move", "avg"]
    assert r["readings"][1]["text"] == "forming until 10:00"
    r = sidenow.read(5000, f, BAND)                                        # 150 points down: all four say PUT
    assert r["score"] == -4 and r["side"] == "PE" and all(x["dir"] == -1 for x in r["readings"])
    up = 2 * 25000.0 - f
    assert sidenow.read(5000, up, BAND)["side"] == "CE"
    # no band: three readings are left, and they still give the side
    r = sidenow.read(5000, f, None)
    assert r["score"] == -3 and r["readings"][0]["text"] == "no band for today"
    # rows after i are never read: a different future gives the same answer
    g = f.copy(); g[5001:] = 99999.0
    assert sidenow.read(5000, g, BAND) == sidenow.read(5000, f, BAND)
    # one reading alone is no side; no forward is no reading
    one = np.full(6000, 25000.0); one[100] = 25020.0; one[4990:] = 25012.0
    r = sidenow.read(5000, one, BAND)
    assert r["score"] == 1 and r["side"] is None
    assert sidenow.read(10, np.full(100, np.nan), BAND) is None and sidenow.read(500, f[:100], BAND) is None


def test_the_counted_record_is_read_by_agreement_and_day_kind(tmp_path):
    rec = {"n_days": 30, "to": "2026-12-02", "normal": {"any": {"n": 100, "won": 35, "sum": 10.0},
                                                         "3": {"n": 50, "won": 22, "sum": 225.0}, "4": {"n": 5, "won": 5, "sum": 50.0}},
           "expiry": {}}
    r = sidenow.record(-3, False, rec)
    assert (r["n"], r["won_pct"], r["mean"], r["base_won_pct"], r["base_mean"], r["days"]) == (50, 44, 4.5, 35, 0.1, 30)
    assert sidenow.record(4, False, rec) is None                           # five buys are not a record
    assert sidenow.record(3, True, rec) is None and sidenow.record(3, False, {}) is None
    p = tmp_path / "s.json"; p.write_text(json.dumps(rec), encoding="utf-8")
    assert sidenow.load(str(p)) == rec and sidenow.load(str(tmp_path / "none.json")) is None


def test_the_voice_names_the_book_in_plain_words():
    assert voice.book_words("noise_brk")["name"] == "Nifty leaves its usual range for that time" and voice.book_words("noise_brk")["short"] == "Breakout"
    assert voice.book_words("xyz") == {"book": "xyz", "name": "xyz", "short": "xyz", "what": ""}
    h = {"rr": "PE", "strike": 25650.0, "lots": 7, "ret_pct": 3.2, "peak_pct": 4.0, "exits": [{"kind": "TIME", "at": "15:20"}],
         "floor_arms_pct": None, "level": "HOLD", "nearest": None, "stale": None, "from": voice.book_words("spot_orb45"), "held_s": 125}
    head, _lines = voice.Voice._say_hold(h)
    assert "Break of the first 45 minutes' range gave this trade. Buys the first break of the 09:15 to 10:00 high or low." in head and "spot_orb45" not in head
