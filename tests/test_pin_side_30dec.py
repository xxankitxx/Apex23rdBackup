"""30 Dec 2026: Vajra's pin risk levels read from the end of its own tape, and the fuller Side watch reading. Made-up data only."""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_sidewatch_16dec import DAY, EXP, _day, _file  # noqa: E402

from apex import pinrisk as P  # noqa: E402
from apex.engine import sidewatch as SW  # noqa: E402

NOW = 1798602600.0                                             # 30 Dec 2026, 09:20 IST


def _tape(tmp_path, *rows, tail=b""):
    d = tmp_path / "tapes" / "2026-12-30"
    d.mkdir(parents=True, exist_ok=True)
    (d / "round_tape.jsonl").write_bytes(b"".join(json.dumps(r).encode() + b"\n" for r in rows) + tail)
    return str(tmp_path)


def _row(spot, lo=25305.0, up=25435.0, ts=NOW, **kw):
    return dict({"ts": int(ts * 1000), "spot": spot, "lower": lo, "upper": up, "health": "ok", "levels_stale": False}, **kw)


def test_the_nearer_level(tmp_path):
    v = P.read(NOW + 1, _tape(tmp_path, _row(25310.0), _row(25404.55)))
    assert v["ok"] and v["near"] == "upper" and v["to_upper"] == 30.45 and v["to_lower"] == 99.55      # the last line counts
    assert P.read(NOW, _tape(tmp_path, _row(25330.0)))["near"] == "lower"
    assert P.read(NOW, _tape(tmp_path, _row(25370.0)))["near"] is None                                  # exactly between them
    assert P.read(NOW, _tape(tmp_path, _row(25500.0)))["near"] == "upper"                               # beyond the upper level
    assert P.read(NOW, _tape(tmp_path, _row(25200.0)))["near"] == "lower"


def test_a_line_half_written_and_a_long_file(tmp_path):
    rows = [_row(25310.0)] * 500 + [_row(25400.0)]
    assert P.read(NOW, _tape(tmp_path, *rows, tail=b'{"ts":17986026'))["spot"] == 25400.0


def test_nothing_is_said_without_a_fresh_whole_reading(tmp_path):
    assert P.read(NOW, str(tmp_path / "none"))["why"] == "Vajra is not running today"
    assert P.read(NOW + 11, _tape(tmp_path, _row(25400.0)))["ok"] is False                              # eleven seconds old
    for bad in (_row(25400.0, lo=None), _row(None), _row(25400.0, lo=25500.0), _row(float("nan")), {"ts": "x", "spot": 1}, {"ts": None}):
        assert P.read(NOW, _tape(tmp_path, bad))["ok"] is False
    assert P.read(NOW, _tape(tmp_path))["ok"] is False


def test_the_gateway_serves_it_and_never_fails(monkeypatch):
    from apex import gateway
    assert any(getattr(r, "path", None) == "/api/pin" for r in gateway.app.routes)
    ask = lambda: json.loads(gateway.pin_levels().body)
    monkeypatch.setattr(P, "read", lambda: {"ok": True, "near": "upper"})
    P._kept["t"] = -1e9
    assert ask() == {"ok": True, "near": "upper"}
    monkeypatch.setattr(P, "read", lambda: 1 / 0)
    P._kept["t"] = -1e9
    assert ask()["ok"] is False
    P._kept["t"] = -1e9


def test_the_side_watch_tells_its_story_and_keeps_it_over_a_restart(tmp_path):
    p = _file(tmp_path)
    D = _day(n=5000, c=150.0, p=260.0)
    s = SW.Live(DAY, EXP, p)
    s.minute(D, 59)
    v = json.loads(json.dumps(s.minute(D, 2999)))                                                       # 10:05: three candles closed, one forming
    st = v["story"]
    assert [b[0] for b in st["put"]["bars"]] == [0, 1, 2] and st["put"]["now"][0] == 3 and st["next"] == "10:15"
    b = st["put"]["bars"][0]
    assert b[1:5] == [260.0] * 4 and 200.0 < b[5] < 260.0                                               # open, high, low, close and the line at the close
    assert (st["put"]["above"], st["put"]["below"], st["put"]["of"], st["call"]["below"]) == (1, 0, 1, 1)
    assert st["turns"] == [["09:16", "unsettled", "unsettled"], ["10:05", "away", "clear"]]
    r = SW.Live(DAY, EXP, p)
    assert r.restore(v) and r.bars == s.bars and r.turns == s.turns
    v["state"]["bars"] = {"x": 1}                                                                       # a damaged drawing never costs the states
    r = SW.Live(DAY, EXP, p)
    assert r.restore(v) and r.bars == {} and r.st == s.st
    old = json.loads(json.dumps(s.v)); del old["state"]["bars"], old["state"]["turns"]                  # a file from before today
    assert SW.Live(DAY, EXP, p).restore(old)


def test_the_verdict_survives_a_broken_drawing(tmp_path, monkeypatch):
    monkeypatch.setattr(SW.Live, "_story", lambda *a: 1 / 0)
    v = SW.Live(DAY, EXP, _file(tmp_path)).minute(_day(c=150.0, p=260.0), 899)
    assert v["ok"] and v["calls"] == "away" and v["story"] is None


def test_the_page_scripts():
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run(["node", os.path.join(here, "trade_support_30dec.cjs")], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
