"""25 Dec 2026 (docs/195 section 5.1): what a correct record of an option's own levels must do. Evidence only: no trade reads it."""
import json
import os
import pickle
import random
from datetime import datetime
from types import SimpleNamespace as NS

from apex import config
from apex import engine_main as em
from apex.engine import strike_levels as slm

K = "NIFTY|OPT|2026-12-29|25350|PE"
T = 1_798_083_900.0                       # 24 Dec 2026, 09:15:00
H10 = 10 * 60


def feed(sl, prices, t0, hm=None):
    ev = []
    for i, p in enumerate(prices):
        ev += sl.add(t0 + i, K, p, hm if hm is not None else 555 + int((t0 + i - T) // 60))
    return ev


def _peak(sl, t0=T + 3600):
    """Six minutes with one peak of 110 in the third, then 400 s at 100: day high and swing high at one price."""
    for i, h in enumerate([100, 104, 110, 103, 101, 100]):
        sl.add(t0 + i * 60, K, 99.0, H10)
        sl.add(t0 + i * 60 + 30, K, float(h), H10)
    feed(sl, [100.0] * 400, t0 + 360, H10)
    return t0 + 760


def _walk(seed, n=9000, p=120.0):
    r, out = random.Random(seed), []
    for _ in range(n):
        p = max(2.0, p * (1 + r.gauss(0, 0.0016) + (r.random() < 0.002) * r.gauss(0, 0.02)))
        out.append(round(p * 20) / 20)
    return out


# ── the opening range ────────────────────────────────────────────────────
def test_a_range_still_forming_only_grows():
    """The 24 Dec line docs/195 quotes: 76.10 passed by 81 at 09:15:01 was written as a broken opening range."""
    ev = feed(slm.StrikeLevels("2026-12-24"), [76.10, 81.0], T)
    assert [(e["label"], e["ev"], e["dir"], e["level"], e["px"]) for e in ev] == [
        ("range so far high", "range grows", "UP", 76.10, 81.0)]


def test_the_finished_range_breaks_once():
    sl = slm.StrikeLevels("2026-12-24")
    assert not [e for e in feed(sl, [100.0, 104.0] + [102.0] * 898, T) if e["ev"] == "break"]
    b = [e for e in feed(sl, [102.0, 102.0, 105.5, 102.0, 105.5], T + 900) if "OR high" in e["names"]]
    assert [(e["ev"], e["level"], e["made"]) for e in b] == [("break", 104.0, int(T + 1))]


def test_the_range_is_made_when_printed_and_known_at_0930():
    sl = slm.StrikeLevels("2026-12-24")
    feed(sl, [100.0, 104.0] + [102.0] * 898, T)
    assert "range so far high" in sum([r["names"] for r in sl.rows(K)], [])
    assert sl.view(K, 102.0)["or_so_far"] is True                             # what a trade bought now would carry
    feed(sl, [102.0], T + 900)
    lab = {r[1]: r for r in sl._levels(sl.s[K], K)}
    assert lab["OR high"][3:] == (T + 1, T + 900) and "or_so_far" not in sl.view(K, 102.0)


# ── one price, one event ─────────────────────────────────────────────────
def test_one_price_is_one_event_with_all_its_names():
    sl = slm.StrikeLevels("2026-12-24")
    t = _peak(sl)
    ev = sl.add(t, K, 112.0, H10)
    assert len(ev) == 1 and ev[0]["names"] == ["day high", "swing high"] and ev[0]["label"] == "day high"
    assert ev[0]["id"] == "2026-12-29|25350|PE|110.00|UP"
    sl.add(t + 1, K, 100.0, H10)
    assert sl.add(t + 2, K, 112.0, H10) == []                                 # nor again later under its other name


def test_a_price_breaks_again_only_after_the_premium_turned_there_again():
    sl = slm.StrikeLevels("2026-12-24")
    t = _peak(sl)
    a = sl.add(t, K, 112.0, H10)[0]
    t2 = _peak(sl, float((t // 60 + 1) * 60))                                 # back under it, and a new swing high at 110
    b = [e for e in sl.add(t2, K, 111.5, H10) if e["level"] == 110.0]
    assert [e["id"] for e in b] == [a["id"] + "|2"] and a["t"] < b[0]["made"] < b[0]["known"] < b[0]["t"]
    sl.add(t2 + 1, K, 100.0, H10)
    assert not [e for e in sl.add(t2 + 2, K, 111.5, H10) if e["level"] == 110.0]


def test_no_id_is_used_twice_and_every_old_field_is_there():
    for seed in (4, 5, 6):
        sl, ev = slm.StrikeLevels("2026-12-24", {K: {"hi": 131.0, "lo": 101.5, "close": 118.25}}), []
        for i, p in enumerate(_walk(seed)):
            ev += sl.add(T + i, K, p, 555 + i // 60)
        assert len(ev) > 20 and len({e["id"] for e in ev}) == len(ev)
        for e in ev:
            assert {"t", "key", "dir", "level", "label", "px", "kind"} <= set(e) and e["label"] == e["names"][0]
            assert e["made"] is None or e["made"] <= e["known"] <= e["t"]
            json.dumps(e)


# ── when, and which role ─────────────────────────────────────────────────
def test_a_swing_is_known_two_bars_after_it_was_made():
    sl = slm.StrikeLevels("2026-12-24")
    _peak(sl)
    piv = [r for r in sl._levels(sl.s[K], K) if r[1] == "swing high" and r[0] == 110.0][0]
    assert piv[3:] == (T + 3600 + 150, T + 3600 + 300)


def test_first_role_and_present_role():
    sl = slm.StrikeLevels("2026-12-24", prior={K: {"hi": 90.0, "lo": 60.0, "close": 80.0}})
    feed(sl, [100.0] * 5, T + 3600, H10)
    row = [r for r in sl.rows(K, 100.0) if r["names"] == ["prior high"]][0]
    assert (row["was"], row["now"], row["made"]) == ("resistance", "support", None)     # yesterday's high, support today
    ev = sl.add(T + 3700, K, 88.0, H10)
    assert [(e["label"], e["was"], e["kind"], e["dir"]) for e in ev] == [("prior high", "resistance", "support", "DOWN")]


def test_the_first_role_is_the_oldest_names():
    sl = slm.StrikeLevels("2026-12-24", prior={K: {"hi": 150.0, "lo": 110.0, "close": 130.0}})
    e = sl.add(_peak(sl), K, 112.0, H10)[0]                                   # today's high at yesterday's low
    assert e["names"] == ["day high", "swing high", "prior low"] and (e["was"], e["kind"]) == ("support", "resistance")


def test_a_slow_break_of_the_day_low_counts():
    """The low moved down with the price, so only a fall of more than 1 % inside one second was ever a day-low break."""
    up = [100.0] * 5 + [100 + .0075 * i for i in range(401)]
    ev = feed(slm.StrikeLevels("2026-12-24"), up + [103 - .2 * i for i in range(26)], T + 3600, H10)
    ev = [e for e in ev if "day low" in e["names"]]
    assert [(e["level"], e["dir"], e["made"]) for e in ev] == [(100.0, "DOWN", int(T + 3600))] and 98.7 < ev[0]["px"] < 99.0


# ── after a break ────────────────────────────────────────────────────────
def test_what_happened_after_a_break():
    for path, want, role in (([112.0] * 30 + [109.0], "came back", "resistance"),
                             ([112.0] * 302, "stayed beyond", "support")):
        sl = slm.StrikeLevels("2026-12-24")
        t = _peak(sl)
        e = sl.add(t, K, 112.0, H10)[0]
        sl.follow(e)
        assert feed(sl, path, t + 1, H10) == []
        a = sl.take_after()
        assert [(x["after"], x["id"], x["role"]) for x in a] == [(want, e["id"], role)] and sl.take_after() == []
        assert {r["p"]: r for r in sl.rows(K)}[110.0]["broke"] == ["UP", int(t), want]
    assert a[0]["s"] == 300 and a[0]["far_pct"] == round(100 * (112 / 110 - 1), 2)


def test_silence_is_not_an_answer():
    sl = slm.StrikeLevels("2026-12-24")
    t = _peak(sl)
    sl.follow(sl.add(t, K, 112.0, H10)[0])
    sl.add(t + 200, K, 113.0, H10)                                            # no price for 200 s, still beyond
    assert [x["after"] for x in sl.take_after()] == ["not seen"]
    sl = slm.StrikeLevels("2026-12-24")
    assert sl.add(_peak(sl) + 500, K, 112.0, H10)[0]["gap_s"] == 501          # it broke while nobody was looking


# ── what others read ─────────────────────────────────────────────────────
def test_the_view_and_the_day_file_keep_their_form(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LEARN_DIR", str(tmp_path))
    sl = slm.StrikeLevels("2026-12-24", prior={K: {"hi": 120.0, "lo": 90.0, "close": 95.0}})
    _peak(sl)
    assert sl.view(K, 100.0) == {"px": 100.0, "res": [[110, "day high"], [110, "swing high"], [120.0, "prior high"]],
                                 "sup": [[99.0, "day low"], [95.0, "prior close"], [90.0, "prior low"]],
                                 "room_up_pct": 10.0, "room_dn_pct": 1.0}     # written with the class as shipped
    slm.save_day(sl)
    d = json.load(open(os.path.join(config.LEARN_DIR, "strike_levels.json"), encoding="utf-8"))
    assert d == {"day": "2026-12-24", "levels": {K: {"hi": 110, "lo": 99.0, "close": 100.0}}}
    assert slm.load_prior("2026-12-28") == d["levels"]
    assert sl.view("nothing", 1.0, T) == {} and sl.rows("nothing") == [] and sl.add(T, K, 0, 555) == []


def test_the_engine_writes_once_a_step_and_says_what_became_of_a_break(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PAPER_DIR", str(tmp_path))
    e = em.Engine.__new__(em.Engine)
    e.day, e.strike_lv, e.now_dt = "2026-12-24", slm.StrikeLevels("2026-12-24"), datetime(2026, 12, 24, 10, 0, tzinfo=config.IST)
    held = NS(pos={"key": K})
    e.books = {"held": held, "flat": NS(pos=None)}
    opens, keep = [], em._append_rows
    monkeypatch.setattr(em, "_append_rows", lambda p, rs: (opens.append((os.path.basename(p), len(rs))), keep(p, rs)))
    far = "NIFTY|OPT|2026-12-29|24000|PE"

    def step(t, px, px2=50.0):
        e._strike_levels({"now_s": t, "spot": 25350.0, "options": [
            {"key": K, "ltp": px, "age": .1, "strike": 25350.0, "rr": "PE"},
            {"key": far, "ltp": px2, "age": .1, "strike": 24000.0, "rr": "PE"}]})
    t = _peak(e.strike_lv)
    step(t, 100.0)
    step(t + 1, 112.0)
    step(t + 2, 112.5)
    step(t + 3, 109.0, 60.0)
    assert opens == [("strikes_2026-12-24.jsonl", 1), ("breaks_after_2026-12-24.jsonl", 1)]

    def rows(n):
        return [json.loads(x) for x in open(os.path.join(config.PAPER_DIR, f"{n}_2026-12-24.jsonl"), encoding="utf-8")]
    a, b = rows("strikes"), rows("breaks_after")
    assert a[0]["time"] == "10:00:00" and a[0]["strike"] == 25350.0 and a[0]["rr"] == "PE"
    assert (b[0]["id"], b[0]["after"], b[0]["s"], b[0]["far_pct"]) == (a[0]["id"], "came back", 2, 2.27)
    assert held.pos["sr_breaks"] == [["10:00:00", "UP", "day high", 110.0]]


# ── a restart ────────────────────────────────────────────────────────────
def test_the_state_goes_through_a_restart():
    sl = slm.StrikeLevels("2026-12-24")
    t = _peak(sl)
    new, other = slm.StrikeLevels("2026-12-24"), slm.StrikeLevels("2026-12-28")
    new.load(pickle.loads(pickle.dumps(sl.dump(), protocol=5)))
    assert new.view(K, 100.0, t) == sl.view(K, 100.0, t) and new.rows(K) == sl.rows(K) != []
    for st in (sl.dump(), None, {}, {"day": "2026-12-28", "v": -1, "s": {K: 1}}):
        other.load(st)
        assert other.s == {}                                                  # never another day's, never another form


def test_the_engine_keeps_the_levels_over_a_restart(tmp_path, monkeypatch):
    import time
    from collections import deque
    monkeypatch.setattr(config, "PAPER_DIR", str(tmp_path))

    def bare():
        e = em.Engine.__new__(em.Engine)
        e._reset_fwd()
        e.mode, e.day, e.now_dt = "live", "2026-12-24", datetime(2026, 12, 24, 12, 50, tzinfo=config.IST)
        e.now_s, e.said = time.time() - 1., []
        e.ev = lambda *a: e.said.append(a)
        e.regime, e.impulse = em.Regime(), em.ImpulseWindow(config.PB_WINDOW_S)
        e.fut_hist, e.spot_hist, e._day_hi, e._day_lo, e.day_state = deque(), deque(), 25400., 25300., None
        e.strike_lv = slm.StrikeLevels("2026-12-24")
        return e
    a = bare()
    _peak(a.strike_lv)
    a._save_warm()
    b = bare()
    b._day_hi = None
    b._restore_warm("2026-12-24")
    assert b.strike_lv.s[K]["hi"] == 110.0 and b._day_hi == 25400. and "restored" in b.said[0][1]
    a.strike_lv.dump = lambda: {"day": "2026-12-24", "v": slm.STATE_V}        # a damaged part: the rest still comes back
    a._save_warm()
    c = bare()
    c._day_hi, c._err_t = None, {}
    c._restore_warm("2026-12-24")
    assert c.strike_lv.s == {} and c._day_hi == 25400. and "restored" in c.said[0][1]
