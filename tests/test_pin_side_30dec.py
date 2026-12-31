"""30 and 31 Dec 2026: the pin risk levels worked out from this system's own feed, and the fuller Side watch reading. Made-up data only."""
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


EXP5 = "2027-01-05"


def _q(over=None):
    """Prices around 25,400 as on 30 Dec at 09:20: Vajra set 25,435 and 25,305 from them (its level record)."""
    px = {(25400, "call"): (170.0, 171.0), (25400, "put"): (104.55, 120.0), (25350, "call"): (199.0, 199.32), (25450, "put"): (127.0, 151.2),
          (25300, "call"): (230.0, 230.0), (25500, "put"): (156.0, 180.0)}
    px.update(over or {})
    return lambda k, right: px.get((int(k), right))


def test_the_plain_formula_is_vajras_golden_case():
    """Vajra's own worked example: Nifty 24,110, averages 75 and 95, forward 10 above: 24,125 and 24,035."""
    q = {(24100, "call"): (35.0, 40.0), (24100, "put"): (15.0, 20.0), (24050, "call"): (70.0, 75.0), (24150, "put"): (50.0, 95.0)}
    get = lambda k, r: q.get((k, r))
    assert P.forward(24110.0, get, None) == (24100, 24120.0)
    assert P.levels(24110.0, 24100, 10.0, get, True) == (24035.0, 24125.0)
    assert P.forward(24110.0, get, 24131.0) == (24100, 24131.0) and P.forward(24110.0, get, float("nan")) is None


def test_other_days_pull_a_far_level_nearer_and_never_under_25_points():
    lo, up = P.levels(25404.55, 25400, 65.45, _q(), False)
    lo0, up0 = P.levels(25404.55, 25400, 65.45, _q(), True)
    assert up <= up0 and lo >= lo0 and up - 25404.55 >= 25 and 25404.55 - lo >= 25
    assert P.levels(25404.55, 25400, 65.45, _q({(25350, "call"): (199.0, 0.0)}), False) is None       # no average price yet
    assert P.levels(25404.55, 25400, 65.45, _q({(25450, "put"): None}), False) is None


def test_set_at_0920_then_every_20_minutes_and_held_between():
    pin = P.Pin()
    assert pin.step(NOW - 1, 25404.55, _q(), None, False) == ({"ok": False, "why": "The levels are set at 09:20"}, None)
    a, new = pin.step(NOW, 25404.55, _q(), None, False)
    assert a["ok"] and new["slot"] == 0 and new["upper"] == a["upper"] and not a["held"]
    b, new = pin.step(NOW + 1199, 25420.0, _q(), None, False)
    assert new is None and (b["upper"], b["lower"]) == (a["upper"], a["lower"]) and b["near"] == "upper"
    assert pin.step(NOW + 1199, a["lower"] - 5, _q(), None, False)[0]["near"] == "lower"                # beyond a level is nearest to it
    assert pin.step(NOW + 1199, (a["upper"] + a["lower"]) / 2, _q(), None, False)[0]["near"] is None
    c, new = pin.step(NOW + 1200, 25404.55, _q(), None, False)
    assert new["slot"] == 1 and c["set_at"] == NOW + 1200


def test_a_missing_price_keeps_the_old_levels_says_so_and_tries_again():
    pin = P.Pin()
    assert pin.step(NOW, 25404.55, lambda k, r: None, None, False)[0]["why"].startswith("Waiting for option prices")
    assert pin.step(NOW + 5, 25404.55, _q(), None, False)[0]["ok"] is False                             # not again at once
    a, _ = pin.step(NOW + 30, 25404.55, _q(), None, False)
    assert a["ok"]
    b, new = pin.step(NOW + 1200, 25404.55, lambda k, r: None, None, False)
    assert b["ok"] and b["held"] and new is None and b["upper"] == a["upper"]
    c, new = pin.step(NOW + 1231, 25404.55, _q(), None, False)
    assert new and not c["held"]
    bad = pin.step(NOW + 2400, 25404.55, _q({(25400, "call"): (600.0, 1.0)}), None, False)               # a forward 495 points away
    assert bad[0]["held"] and bad[1] is None
    assert pin.step(NOW + 2401, None, _q(), None, False)[0]["ok"] is False


def test_after_1530_nifty_is_read_from_the_options():
    pin, close = P.Pin(), NOW - P.FIRST + P.INDEX_STOPS
    pin.step(close - 5, 25404.55, _q(), None, False)
    v = pin.step(close + 60, 25700.0, _q({(25700, "call"): (20.0, 1.0), (25700, "put"): (250.05, 1.0)}), None, False)[0]
    assert v["ok"] and abs(v["spot"] - (25469.95 - 60.9)) < 0.01                                       # not the auction's 25,700


def test_a_new_day_starts_empty():
    pin = P.Pin()
    pin.step(NOW, 25404.55, _q(), None, False)
    assert pin.step(NOW + 86400 - 60, 25404.55, _q(), None, False)[0]["ok"] is False


class _T:
    """The shared table, small: Nifty, the future and the options of two expiries."""

    def __init__(self, now, state=2):
        self.now, self.ctl = now, {"reg_version": 7, "feed_state": state}
        self.items = [dict(id=0, sym="NIFTY", kind="spot", expiry="", strike=0.0, right=""),
                      dict(id=1, sym="NIFTY", kind="fut", expiry="2027-01-25", strike=0.0, right="")]
        self.rows = np.zeros(40, dtype=[("seq", "u8"), ("recv_ns", "i8"), ("ltt", "f8"), ("ltp", "f8"), ("avg", "f8")])
        self.put(0, 25404.55, float("nan"))
        self.put(1, 25500.0, 25500.0)
        q = _q()
        for e, off in ((EXP5, 0.0), ("2027-01-12", 90.0)):
            for k in range(25300, 25501, 50):
                for right in ("call", "put"):
                    i = len(self.items)
                    self.items.append(dict(id=i, sym="NIFTY", kind="opt", expiry=e, strike=float(k), right=right))
                    v = q(k, right)
                    if v:
                        self.put(i, v[0] + off, v[1] + off)
        with open(P.config.INSTRUMENTS_JSON, "w", encoding="utf-8") as f:
            json.dump({"version": 7, "items": self.items}, f)

    def put(self, i, px, avg, at=None, ltt=None):
        at = self.now if at is None else at
        self.rows[i] = (2, int(at * 1e9), at if ltt is None else ltt, px, avg)

    def c(self, k):
        return self.ctl[k]

    def now_ns(self):
        return int(self.now * 1e9)


def _record():
    return os.path.join(P.config.LEARN_DIR, "pinrisk_2026-12-30.jsonl")


def test_the_feeds_table_is_enough_and_a_restart_goes_on(monkeypatch):
    if os.path.exists(_record()):
        os.remove(_record())
    t = _T(NOW)
    v = P.Reader(t).read()
    assert v["ok"] and v["source"] == "own" and v["spot"] == 25404.55 and v["near"] == "upper"
    assert len(open(_record(), encoding="utf-8").readlines()) == 1
    t.now = NOW + 300
    for i in range(2, len(t.items)):
        t.rows["avg"][i] *= 2                                                                      # a fresh setting would differ
    t.put(0, 25390.0, float("nan"))
    again = P.Reader(t).read()                                                                     # the gateway restarted
    assert (again["upper"], again["lower"], again["set_at"]) == (v["upper"], v["lower"], v["set_at"]) and again["spot"] == 25390.0
    t.put(0, 25390.0, float("nan"), at=t.now - 11)
    assert P.Reader(t).read()["ok"] is False                                                       # Nifty eleven seconds old
    os.remove(_record())


def test_yesterdays_prices_and_practice_sessions():
    t = _T(NOW)
    for i in range(2, len(t.items)):
        t.rows["ltt"][i] = NOW - 86400
    assert P.Reader(t).read()["ok"] is False                                                       # last traded yesterday
    assert P.Reader(_T(NOW, state=5)).read()["ok"] is True and not os.path.exists(_record())        # practice: no record
    t = _T(NOW)
    t.ctl["reg_version"] = 8                                                                       # contracts changing under us
    P._kept["t"] = -1e9
    assert P.current(t)["ok"] is False


def test_the_gateway_serves_it_and_never_fails(monkeypatch):
    from apex import gateway
    assert any(getattr(r, "path", None) == "/api/pin" for r in gateway.app.routes)
    ask = lambda: json.loads(gateway.pin_levels().body)
    monkeypatch.setattr(P, "read", lambda t: {"ok": True, "near": "upper"})
    P._kept["t"] = -1e9
    assert ask() == {"ok": True, "near": "upper"}
    monkeypatch.setattr(P, "read", lambda t: 1 / 0)
    P._kept["t"] = -1e9
    assert ask()["ok"] is False
    P._kept["t"] = -1e9


def test_nothing_reads_vajra_any_more():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apex")
    assert "ClaudePinRisk" not in open(os.path.join(root, "pinrisk.py"), encoding="utf-8").read()
    assert "Vajra" not in open(os.path.join(root, "static", "trade-support.js"), encoding="utf-8").read()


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
