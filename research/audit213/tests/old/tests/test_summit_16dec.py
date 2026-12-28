"""15 Dec evening (owner: "Add conductor_summit as my live account. Move all the others to shadow accounts ... I do not
want any market-hour surprises"): the summit rules, the day's future tape, the live readings, the account's step with
the rules and the 14:00 exit, and the two new shadow accounts. docs/142, 145, 146.
The 38-day agreement with the study is research/summit16dec/parity.py (it needs the recorded days)."""
import json
import math
import os
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config, fastlab
from apex.engine import conductor as cond
from apex.engine import learning, paper
from apex.engine import summit as S

DAY, EXP = "2026-12-16", "2026-12-22"


@pytest.fixture(autouse=True)
def _all_rules_on(monkeypatch):
    """16 Dec: the owner switched iv_line off for the live account (config.SUMMIT_RULES_OFF). These tests are of the
    rules themselves, so they run with every rule on; the switch has its own test."""
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {})


def ts(h, m, s=0):
    return datetime(2026, 12, 16, h, m, s, tzinfo=config.IST).timestamp()


NOW = ts(11, 0)


def tape(fn, upto=NOW, start=None):
    t = S.Tape(DAY)
    for sec in range(int(t.t_open if start is None else start), int(upto) + 1):
        t.add(sec, fn(sec - t.t_open))
    return t


class Env:
    def __init__(self, tp=None, iv=20.0, price=None, c60=(), c15=(), prev=()):
        self.tape, self._iv, self._px, self.c60, self.c15, self.prev = tp, iv, price, list(c60), list(c15), list(prev)

    def iv(self):
        return self._iv

    def price(self):
        return self._px

    def crowd(self, side, a, b):
        return self.c60 if b - a > 1800 else self.c15

    def prev_ranges(self):
        return self.prev


def tr(src, rr, pnl, mins_ago, strike=25000, exit_=100.0, now=NOW):
    return {"src": src, "rr": rr, "pnl_rs": pnl, "t_out": now - 60 * mins_ago, "strike": float(strike), "entry": 100.0, "exit": exit_}


def no(book, side, closed=(), env=None, rules=S.SUMMIT_RULES, now=NOW, strike=25000, facts=None):
    return S.refuse(book, side, strike, now, list(closed), env or Env(), rules, facts)


# ── the clock and the tape ──────────────────────────────────────────────────────
def test_clock_helpers():
    assert S.open_epoch(DAY) == ts(9, 15) and S.expiry_epoch(EXP) == datetime(2026, 12, 22, 15, 30, tzinfo=config.IST).timestamp()
    assert S.tod_s(ts(14, 0)) == 14 * 3600 and S.N == fastlab.N and S.YEAR_S == fastlab.YEAR_S
    assert S.fam("ts_c20_9y") == "Leader" and S.fam("apex_edge") == "Pullback" and S.fam("spot_orb45") == "Opening range"
    assert S.fam("noise_brk") == "noise_brk" and S.fam("spot_pb45") == "spot_pb45"
    assert set(S.BOOKS) <= set(config.VARIANTS) and not set(S.CROWD_BOOKS) & set(S.BOOKS) and len(S.CROWD_BOOKS) == 115
    assert set(S.CROWD_BOOKS) <= set(config.VARIANTS)              # every crowd book still exists in the engine


def test_tape_fills_forward_and_reads_only_the_past():
    t = S.Tape(DAY)
    assert not t.ok() and t.day_range() is None and t.first_range(1800) is None
    assert not t.add(t.t_open - 0.4, 25000.0) and not t.ok()        # 09:14:59.6 is not the open
    assert not t.add(t.t_open - 5, 25000.0) and not t.add(t.t_open + 10, float("nan")) and not t.add(t.t_open + 10, 0.0)
    assert not t.add(t.t_open + 10, None) and not t.add("x", 25000.0) and not t.add(t.t_open + S.N, 25000.0)
    assert t.add(t.t_open + 10, 25000.0)                            # the first price fills the seconds before it
    assert t.at(t.t_open) == 25000.0 and t.first == 10
    assert t.add(t.t_open + 20, 25010.0) and t.at(t.t_open + 15) == 25000.0 and t.at(t.t_open + 20) == 25010.0
    assert not t.add(t.t_open + 12, 99999.0)                        # an older second never rewrites the tape
    assert t.add(t.t_open + 20.7, 25012.0) and t.at(t.t_open + 20) == 25012.0    # the same second: the latest price
    assert t.at(t.t_open + 500) == 25012.0                          # asked past the last price: the last price
    assert t.at(t.t_open + 20, 60) == 25000.0                       # a look-back before the open reads the open
    assert t.vs_open(t.t_open + 20) == 12.0 and t.window(t.t_open + 20, 900) == (25012.0, 25000.0)
    assert t.day_pos(t.t_open + 20) == 1.0 and t.day_pos(t.t_open + 15) == 0.0
    assert t.first_range(1800) == 12.0 and t.day_range() == 12.0


def test_tape_from_a_recorded_array_matches_the_studys_fill():
    raw = np.full(S.N, np.nan)
    raw[[3, 4, 9, 100, 2000]] = [25000, 25004, 24990, 25050, 25020]
    t = S.Tape.from_array(DAY, raw)
    a = raw.copy()                                                  # research/best15dec/rebuild3.fser
    last = np.nan
    for i in range(len(a)):
        if np.isfinite(a[i]):
            last = a[i]
        else:
            a[i] = last
    a[:3] = a[3]
    assert np.array_equal(t.ff[:2001], a[:2001]) and t.k == 2000
    assert t.first_range(1800) == np.nanmax(raw[:1800]) - np.nanmin(raw[:1800]) == 60.0
    late = np.full(S.N, np.nan)
    late[1900] = 25000.0
    assert S.Tape.from_array(DAY, late).first_range(1800) is None   # no price in the first 30 minutes: no reading


def test_tape_and_ranges_survive_a_restart(tmp_path):
    f = str(tmp_path / "summit")
    t = tape(lambda i: 25000.0 + (i % 50), upto=ts(15, 20))
    assert t.save(f) and os.path.exists(os.path.join(f, S.TAPE_FILE))
    t2 = S.Tape(DAY)
    assert t2.load(f) and t2.k == t.k and t2.first == 0 and np.array_equal(t2.ff[:t.k + 1], t.ff[:t.k + 1])
    assert t2.add(ts(15, 21), 25100.0) and t2.at(ts(15, 21)) == 25100.0
    assert not S.Tape("2026-12-17").load(f)                         # another day's tape is not this day's
    rows = S.read_ranges(f)
    assert rows[DAY]["range"] == 49.0 and rows[DAY]["upto"] == t.k
    assert S.prev_ranges(f, "2026-12-17") == [49.0] and S.prev_ranges(f, DAY) == []      # today is never its own past
    # a day whose tape stopped before 15:15 is not a full day's range
    json.dump({"2026-12-10": {"range": 80.0, "upto": 22000, "from_open": True}, "2026-12-11": {"range": 10.0, "upto": 9000, "from_open": True},
               "2026-12-14": {"range": "x", "upto": 22000, "from_open": True}, "2026-12-15": {"range": 120.0, "upto": 22500, "from_open": True}},
              open(os.path.join(f, "ranges.json"), "w"))
    assert S.prev_ranges(f, DAY) == [80.0, 120.0]
    with open(os.path.join(f, "ranges.json"), "w") as fh:
        fh.write("{broken")
    assert S.read_ranges(f) == {} and S.prev_ranges(f, DAY) == [] and S.read_ranges(f, strict=True) is None
    assert t.save(f) is False and open(os.path.join(f, "ranges.json")).read() == "{broken"      # an unreadable file is never overwritten
    json.dump({"2026-12-15": {"range": 120.0, "upto": 22500, "from_open": False}, "2026-12-14": {"range": 90.0, "upto": 22500}},
              open(os.path.join(f, "ranges.json"), "w"))
    assert S.prev_ranges(f, DAY) == []                              # a day whose tape did not start at the open is no full day
    with open(os.path.join(f, S.TAPE_FILE), "wb") as fh:
        fh.write(b"junk")
    assert not S.Tape(DAY).load(f)                                  # a damaged file is no tape, and no crash
    assert S.Tape(DAY).save(f) is False                             # an empty tape is not saved


def test_ranges_keep_at_most_five_days(tmp_path):
    f = str(tmp_path)
    json.dump({f"2026-12-{d:02d}": {"range": float(d), "upto": 22500, "from_open": True} for d in range(1, 12)}, open(os.path.join(f, "ranges.json"), "w"))
    assert S.prev_ranges(f, DAY) == [7.0, 8.0, 9.0, 10.0, 11.0]


# ── alpha's six rules ───────────────────────────────────────────────────────────
def test_filler_trades_only_after_a_losing_leader_trade_on_that_side():
    assert "filler" in no(S.FILL, "CE")
    lost = [tr("ts_c20_9y", "CE", -500.0, 30)]
    assert no(S.FILL, "CE", lost) is None and "filler" in no(S.FILL, "PE", lost)
    assert "filler" in no(S.FILL, "CE", [tr("ts_c20_9y", "CE", -500.0, 60)])           # the window is closed at minute 60
    assert no(S.FILL, "CE", [tr("ts_c20_9y", "CE", -500.0, 59.9)]) is None
    assert "filler" in no(S.FILL, "CE", [tr("ts_c20_9y", "CE", 500.0, 30)])            # a winning Leader trade opens nothing
    assert "filler" in no(S.FILL, "CE", [tr("noise_brk", "CE", -500.0, 30)])
    assert no(S.FILL, "CE", [tr("ts_c20_9y", "CE", 0.0, 30)]) is None                  # a flat trade counts as lost, as in the study


def test_rests_after_losses():
    two = [tr("noise_brk", "CE", -1.0, 40), tr("noise_brk", "PE", -1.0, 29)]
    for b in S.BOOKS[:4]:
        assert "lost twice" in no(b, "PE", two) and "lost twice" in no(b, "CE", two)
    assert no("apex_edge", "CE", [two[0], tr("noise_brk", "PE", -1.0, 30)]) is None    # over at minute 30
    assert no("apex_edge", "CE", [tr("noise_brk", "CE", -1.0, 40), tr("spot_orb45", "PE", -1.0, 10)]) is None   # two families
    assert no("apex_edge", "CE", [tr("noise_brk", "CE", 1.0, 40), tr("noise_brk", "PE", -1.0, 10)]) is None
    lead = [tr("ts_c20_9y", "CE", -1.0, 50)]
    assert "rests 60" in no(S.LEAD, "CE", lead) and no(S.LEAD, "PE", lead) is None and no(S.BRK, "CE", lead) is None
    assert no(S.LEAD, "CE", [tr("ts_c20_9y", "CE", -1.0, 60)]) is None
    other = [tr("noise_brk", "CE", -1.0, 44)]
    assert "rests 45" in no(S.LEAD, "CE", other) and no(S.LEAD, "PE", other) is None and no(S.ORB, "CE", other) is None
    assert no(S.LEAD, "CE", [tr("noise_brk", "CE", -1.0, 45)]) is None
    assert "rests 45" in no(S.LEAD, "CE", other, rules=S.ALPHA_RULES)


def test_leader_volatility_line_fails_open():
    assert "volatility 14.99" in no(S.LEAD, "CE", env=Env(iv=14.99)) and no(S.LEAD, "CE", env=Env(iv=15.0)) is None
    assert no(S.BRK, "CE", env=Env(iv=5.0)) is None and no(S.PULL, "CE", env=Env(iv=5.0)) is None
    for bad in (None, float("nan")):
        f = {}
        assert no(S.LEAD, "CE", env=Env(iv=bad), facts=f) is None and "iv_line" in f["missing"]


def test_opening_range_only_on_the_side_of_the_days_open():
    up, dn, flat = tape(lambda i: 25000.0 + (10 if i > 60 else 0)), tape(lambda i: 25000.0 - (10 if i > 60 else 0)), tape(lambda i: 25000.0)
    assert "against the day's open" in no(S.ORB, "PE", env=Env(up)) and no(S.ORB, "CE", env=Env(up)) is None
    assert "against the day's open" in no(S.ORB, "CE", env=Env(dn)) and no(S.ORB, "PE", env=Env(dn)) is None
    assert no(S.ORB, "CE", env=Env(flat)) is None and no(S.ORB, "PE", env=Env(flat)) is None
    f = {}
    assert no(S.ORB, "CE", env=Env(None), facts=f) is None and "or_open" in f["missing"]
    assert no(S.ORB, "CE", env=Env(S.Tape(DAY))) is None            # a tape with no price yet is no reading
    late = tape(lambda i: 25000.0 - (10 if i > 4000 else 0), start=ts(10, 0))     # an engine started at 10:00
    f = {}
    assert not late.from_open() and no(S.ORB, "CE", env=Env(late), facts=f) is None and "or_open" in f["missing"]
    f = {}
    assert no(S.LEAD, "CE", env=Env(tape(lambda i: 25000.0 + i, start=ts(10, 0))), facts=f) is None and "high_call" in f["missing"]
    assert tape(lambda i: 25000.0, start=ts(9, 17)).from_open() and not tape(lambda i: 25000.0, start=ts(9, 17, 1)).from_open()


# ── the eight summit rules ──────────────────────────────────────────────────────
def test_crowd_rules():
    won7 = [True] * 7 + [False] * 3
    for b in (S.LEAD, S.BRK):
        assert "already won (7 of 10)" in no(b, "CE", env=Env(c60=won7))
        assert no(b, "CE", env=Env(c60=[True] * 9)) is None                       # fewer than ten finished trades
        assert no(b, "CE", env=Env(c60=[True] * 6 + [False] * 4)) is None         # under two thirds
        assert no(b, "CE", env=Env(c60=[True] * 2 + [False])) is None
        assert "of 12" in no(b, "CE", env=Env(c60=[True] * 8 + [False] * 4))      # exactly two thirds refuses
    assert no(S.PULL, "CE", env=Env(c60=won7)) is None and no(S.ORB, "CE", env=Env(c60=won7)) is None
    assert no(S.LEAD, "CE", env=Env(c60=won7), rules=S.ALPHA_RULES) is None
    assert "22 other books" in no(S.PULL, "CE", env=Env(c15=[False] * 22 + [True] * 5))
    assert no(S.PULL, "CE", env=Env(c15=[False] * 21 + [True] * 30)) is None
    assert no(S.LEAD, "CE", env=Env(c15=[False] * 40)) is None and no(S.BRK, "CE", env=Env(c15=[False] * 40)) is None


def test_crowd_reading_counts_only_the_frozen_books_finished_trades():
    a, b = S.CROWD_BOOKS[0], S.CROWD_BOOKS[1]
    x = lambda rr, mins, ex, **k: dict({"rr": rr, "t_out": NOW - 60 * mins, "entry": 100.0, "exit": ex}, **k)
    books = {a: [x("CE", 70, 120.0), x("CE", 59, 120.0), x("PE", 10, 120.0), x("CE", 5, 100.0)],
             b: [x("CE", 60, 99.0), x("CE", 1, 130.0, adjustment=True), {"rr": "CE", "entry": 100.0}, x("CE", 0, 101.0)],
             "ts_c20_9y": [x("CE", 5, 150.0)], "ec_noise_brk": [x("CE", 5, 150.0)], "spot_pb45": [x("CE", 5, 150.0)]}
    assert sorted(S.crowd_of(books, "CE", NOW - 3600, NOW)) == [False, False, True, True]     # 59 won, 5 flat = lost, 60 lost, 0 won
    assert S.crowd_of(books, "PE", NOW - 3600, NOW) == [True] and S.crowd_of({}, "CE", 0, NOW) == []
    assert S.crowd_of(books, "CE", NOW - 900, NOW - 1) == [False]                              # a trade closing later is not seen
    live = S.LiveEnv({"now_s": NOW}, {n: SimpleNamespace(trades=v) for n, v in books.items()}, "k", DAY)
    assert sorted(live.crowd("CE", NOW - 3600, NOW)) == [False, False, True, True]


def test_quiet_start_switches_the_breakout_off():
    quiet = tape(lambda i: 25000.0 + (40 if 600 < i < 1800 else 0))                # first 30 minutes: 40 points
    assert "quiet start" in no(S.BRK, "CE", env=Env(quiet, prev=[100.0, 90.0, 110.0]))
    assert no(S.BRK, "CE", env=Env(quiet, prev=[80.0])) is None                    # 40 is not under half of 80
    assert "quiet start" in no(S.BRK, "PE", env=Env(quiet, prev=[80.1]), now=ts(9, 45))
    assert no(S.BRK, "PE", env=Env(quiet, prev=[200.0]), now=ts(9, 44, 59)) is None      # the rule starts at 09:45
    assert no(S.LEAD, "CE", env=Env(quiet, prev=[200.0])) is None and no(S.BRK, "CE", env=Env(quiet, prev=[200.0]), rules=S.ALPHA_RULES) is None
    late = tape(lambda i: 25000.0 + (i % 7), start=ts(9, 35))                      # started at 09:35: its "first 30 minutes" are not known
    for env in (Env(quiet, prev=[]), Env(None, prev=[200.0]), Env(late, prev=[200.0])):   # no earlier day, no tape, a late tape: the rule is off
        f = {}
        assert no(S.BRK, "CE", env=env, facts=f) is None and "quiet_start" in f["missing"]


def _path(now_px, min_ago_px, extreme):
    """a tape that touches `extreme` ten minutes ago, stands at min_ago_px until 60 s ago and at now_px after."""
    i_now = int(NOW - S.open_epoch(DAY))

    def fn(i):
        if i == i_now - 600:
            return extreme
        return now_px if i > i_now - 60 else min_ago_px
    return tape(fn)


def test_breakout_is_refused_on_a_jump_inside_a_pullback():
    assert "one-minute jump" in no(S.BRK, "CE", env=Env(_path(25073.0, 25064.0, 25100.0)))      # +9, 27 short
    assert no(S.BRK, "CE", env=Env(_path(25072.5, 25064.0, 25100.0))) is None                    # +8.5
    assert no(S.BRK, "CE", env=Env(_path(25073.5, 25064.5, 25100.0))) is None                    # 26.5 short
    assert "one-minute jump" in no(S.BRK, "PE", env=Env(_path(24927.0, 24936.0, 24900.0)))
    assert no(S.BRK, "PE", env=Env(_path(25073.0, 25064.0, 25100.0))) is None                    # a put on a rise
    assert no(S.LEAD, "CE", env=Env(_path(25073.0, 25064.0, 25100.0), c60=[])) is None
    f = {}
    assert no(S.BRK, "CE", env=Env(None), facts=f) is None and "jump" in f["missing"]


def test_breakout_does_not_buy_a_contract_back_cheaper_than_the_account_sold_it():
    sold = [tr("noise_brk", "CE", 500.0, 20, exit_=120.0), tr("apex_edge", "PE", 5.0, 10, exit_=300.0)]
    assert "under the 120.00" in no(S.BRK, "CE", sold, Env(price=119.95))
    assert no(S.BRK, "CE", sold, Env(price=120.0)) is None and no(S.BRK, "CE", sold, Env(price=119.0), strike=25050) is None
    assert no(S.BRK, "PE", sold, Env(price=1.0), strike=24000) is None and no(S.PULL, "CE", sold, Env(price=1.0)) is None
    again = sold + [tr("ts_c20_9y", "CE", 5.0, 5, exit_=90.0)]                      # the LAST sale of that contract counts
    assert no(S.BRK, "CE", again, Env(price=95.0)) is None and "under the 90.00" in no(S.BRK, "CE", again, Env(price=89.0))
    f = {}
    assert no(S.BRK, "CE", sold, Env(price=None), facts=f) is None and "cheaper" in f["missing"]


def test_pullback_is_refused_after_a_move_against_it():
    i_now = int(NOW - S.open_epoch(DAY))
    mk = lambda d: tape(lambda i: 25000.0 + (d if i > i_now - 900 else 0.0))
    assert "against it" in no(S.PULL, "CE", env=Env(mk(-25.5))) and no(S.PULL, "CE", env=Env(mk(-25.0))) is None
    assert "against it" in no(S.PULL, "PE", env=Env(mk(25.5))) and no(S.PULL, "PE", env=Env(mk(-40.0))) is None
    assert no(S.BRK, "CE", env=Env(mk(-60.0))) is None and no(S.PULL, "CE", env=Env(mk(-60.0)), rules=S.ALPHA_RULES) is None


def test_leader_takes_no_put_from_two_and_no_call_at_the_days_high():
    assert "no put from 14:00" in no(S.LEAD, "PE", now=ts(14, 0)) and no(S.LEAD, "PE", now=ts(13, 59, 59)) is None
    assert no(S.LEAD, "CE", now=ts(14, 30)) is None and no(S.BRK, "PE", now=ts(14, 30)) is None
    i_now = int(NOW - S.open_epoch(DAY))
    mk = lambda px: tape(lambda i: 25000.0 if i < 100 else (25100.0 if i < 200 else (px if i >= i_now else 25050.0)))
    assert "top tenth" in no(S.LEAD, "CE", env=Env(mk(25090.0))) and no(S.LEAD, "CE", env=Env(mk(25089.0))) is None
    assert no(S.LEAD, "PE", env=Env(mk(25095.0))) is None and no(S.BRK, "CE", env=Env(mk(25095.0))) is None
    f = {}
    assert no(S.LEAD, "CE", env=Env(None), facts=f) is None and "high_call" in f["missing"]


def test_rule_sets_and_the_exit():
    assert S.SUMMIT_RULES[:6] == S.ALPHA_RULES and len(S.SUMMIT_RULES) == 14 and S.POLICIES == {"summit": S.SUMMIT_RULES, "alpha": S.ALPHA_RULES, "s17": S.SUMMIT_RULES}
    assert S.EXIT_RULES == {"summit": ("late_take",), "alpha": (), "s17": ("late_take",)}
    with pytest.raises(ValueError):
        S.refuse(S.LEAD, "CE", 25000, NOW, [], Env(), ("no_such_rule",))
    assert S.take_now(ts(14, 0), 100.0, ts(14, 5), 103.0)
    assert not S.take_now(ts(14, 0), 100.0, ts(14, 4, 59), 150.0) and not S.take_now(ts(14, 0), 100.0, ts(14, 5), 102.99)
    assert not S.take_now(ts(13, 59, 59), 100.0, ts(14, 30), 150.0) and not S.take_now(ts(14, 0), 100.0, ts(14, 9), None)
    assert not S.take_now(None, 100.0, ts(14, 9), 150.0)


# ── the option's volatility from the live chain ─────────────────────────────────
def _chain(F=25040.0, vol=0.14, now=NOW, age=0.3, spread=0.5):
    T = (S.expiry_epoch(EXP) - now) / S.YEAR_S
    rows = []
    for k in range(24700, 25400, 50):
        for rr in ("CE", "PE"):
            px = S._b76(F, float(k), T, vol, rr == "CE")
            rows.append({"key": f"NIFTY|OPT|{EXP}|{k}|{rr}", "id": len(rows), "strike": float(k), "rr": rr, "expiry": EXP,
                         "ltp": round(px, 2), "bid": px - spread, "ask": px + spread, "age": age,
                         "delta": 0.55 if rr == "CE" else -0.55, "iv": 99.0})
    return rows


KEY = f"NIFTY|OPT|{EXP}|25000|CE"


def test_volatility_is_the_studys_formula():
    F, K, T = 25040.0, 25000.0, 5.2 / 365.0
    for vol in (0.09, 0.14, 0.31):
        for call in (True, False):
            px = S._b76(F, K, T, vol, call)
            assert abs(S.iv_pct(F, K, T, px, call) - 100 * vol) < 1e-4
            ref = float(fastlab.iv_of(np.array([F]), K, np.array([T]), np.array([px]), call)[0])
            assert abs(S.iv_pct(F, K, T, px, call) - 100 * ref) < 1e-3          # the study's own function
    assert S.iv_pct(F, K, T, 40.0, True) is None and S.iv_pct(F, K, T, None, True) is None      # at or under intrinsic value
    assert S.iv_pct(float("nan"), K, T, 100.0, True) is None and S.iv_pct(F, K, 0.0, 100.0, True) is None
    assert S.parity_forward([(25000.0, 150.0, 110.0), (25050.0, 120.0, 130.0), (27000.0, 1.0, 2.0)]) == 25040.0
    assert S.parity_forward([]) is None and S.parity_forward([(25000.0, float("nan"), 1.0)]) is None


def test_chain_volatility_reads_the_live_rows_and_refuses_stale_ones():
    rows = _chain(vol=0.14)
    assert abs(S.chain_iv(rows, KEY, NOW) - 14.0) < 0.02
    assert abs(S.chain_iv(_chain(vol=0.22), KEY.replace("CE", "PE"), NOW) - 22.0) < 0.02
    # the row's own "iv" (99) is never used; another expiry's rows do not move the forward
    far = [dict(r, expiry="2026-12-29", key=r["key"].replace(EXP, "2026-12-29"), bid=r["bid"] + 90, ask=r["ask"] + 90) for r in rows]
    assert abs(S.chain_iv(rows + far, KEY, NOW) - 14.0) < 0.02
    assert S.chain_iv(rows, "NIFTY|OPT|x|1|CE", NOW) is None and S.chain_iv([], KEY, NOW) is None and S.chain_iv(None, KEY, NOW) is None
    assert S.chain_iv([dict(r, age=31.0) if r["key"] == KEY else r for r in rows], KEY, NOW) is None       # its own quote is old
    assert S.chain_iv([dict(r, age=None) if r["key"] == KEY else r for r in rows], KEY, NOW) is None
    assert S.chain_iv([dict(r, bid=0.0) if r["key"] == KEY else r for r in rows], KEY, NOW) is None
    assert S.chain_iv([r for r in rows if r["rr"] == "CE"], KEY, NOW) is None                              # no put: no forward
    assert S.chain_iv([dict(r, age=60.0) if r["rr"] == "PE" else r for r in rows], KEY, NOW) is None
    env = S.LiveEnv({"now_s": NOW, "options": rows, "by_key": {r["key"]: r for r in rows}}, {}, KEY, DAY)
    assert abs(env.iv() - 14.0) < 0.02 and env.price() == rows[[r["key"] for r in rows].index(KEY)]["ltp"]
    assert S.LiveEnv({"now_s": NOW}, {}, KEY, DAY).iv() is None and S.LiveEnv({"now_s": NOW}, {}, KEY, DAY).price() is None
    assert S.LiveEnv(None, None, KEY, DAY).tape is None


def test_the_leaders_volatility_is_read_one_second_before_the_signal():
    """the study's reading (research/greeks15dec/feat.py): the signal second already holds the jump that made the signal."""
    calm, jumped = _chain(vol=0.14), _chain(vol=0.19)
    h = S.ChainHist()
    assert h.before(NOW) is None
    h.add(NOW - 3.0, calm); h.add(NOW - 2.8, jumped)                 # too soon after the last copy: not kept
    assert len(h.snaps) == 1
    h.add(NOW - 1.2, calm); h.add(NOW - 0.6, jumped); h.add(NOW, jumped)
    assert h.before(NOW)[0] == NOW - 1.2 and len(h.snaps) == 4
    ctx = {"now_s": NOW, "options": jumped, "by_key": {r["key"]: r for r in jumped}, "summit_chain": h}
    env = S.LiveEnv(ctx, {}, KEY, DAY)
    assert abs(env.iv() - 14.0) < 0.02 and env.iv_src == "1s before"              # not the 19 of the signal second
    calm[0]["bid"] = -1.0                                             # the copy is its own: later changes to the rows do not reach it
    assert abs(S.LiveEnv(ctx, {}, KEY, DAY).iv() - 14.0) < 0.02
    # no copy old enough (the engine has just started), a copy too old, or no quote in it: this step's reading
    for hist in (S.ChainHist(), None):
        env = S.LiveEnv(dict(ctx, summit_chain=hist), {}, KEY, DAY)
        assert abs(env.iv() - 19.0) < 0.02 and env.iv_src == "now"
    old = S.ChainHist(); old.add(NOW - 30.0, calm)
    assert old.before(NOW) is None
    gone = S.ChainHist(); gone.add(NOW - 2.0, [r for r in _chain(vol=0.14) if r["key"] != KEY])
    env = S.LiveEnv(dict(ctx, summit_chain=gone), {}, KEY, DAY)
    assert abs(env.iv() - 19.0) < 0.02 and env.iv_src == "now"
    back = S.ChainHist(); back.add(NOW, calm); back.add(NOW - 100.0, calm)       # a clock that went back starts the history again
    assert len(back.snaps) == 1 and back.snaps[0][0] == NOW - 100.0
    S.ChainHist().add(NOW, [])
    for _ in range(40):
        h.add(NOW + _, calm)
    assert len(h.snaps) == S.ChainHist.KEEP


# ── the accounts ────────────────────────────────────────────────────────────────
ORDER = list(config.VARIANTS)


def test_the_live_account_is_summit_from_its_day_and_the_old_one_before():
    assert config.SUMMIT_FROM == S.FROM == "2026-12-16" and config.validate() == []
    old = cond.live_conductor("2026-12-15", ORDER, log_dir="")
    new = cond.live_conductor(DAY, ORDER, log_dir="")
    assert type(old) is cond.Conductor and isinstance(new, cond.AdaptiveConductor) and new.policy == "summit"
    assert old.name == new.name == cond.BOOK == "conductor"
    four = [m["book"] for m in old.members]
    assert [m["book"] for m in new.members] == [m["book"] for m in cond.Conductor(DAY, ORDER, log_dir="").members] + [S.FILL]
    assert four[0] == S.LEAD and set(four) == set(S.BOOKS[:4])
    assert all(cond.tier_of(m) == 1 for m in new.members) and not cond.benched_member(new.members[-1])
    assert any("CONDUCTOR_SUMMIT" in x for x in new.describe()) and any("late_take" in x for x in new.describe())
    assert [m["book"] for m in cond.AdaptiveConductor(DAY, ["ts_c20_9y", "noise_brk"], "summit", "conductor", log_dir="").members].count(S.FILL) == 0


def test_the_old_account_and_alpha_run_on_as_shadows():
    for name, pol in (("conductor_four", "four"), ("conductor_alpha", "alpha")):
        v = config.VARIANTS[name]
        assert v.get("conductor") and v.get("twin") and v["shadow_policy"] == pol and name in learning.SHADOW_ACCOUNTS
        assert callable(cond.offline_admit(pol))
    assert callable(cond.offline_admit("summit"))
    plain = cond.Conductor(DAY, ORDER, log_dir="")
    four = cond.AdaptiveConductor(DAY, ORDER, "four", "conductor_four", log_dir="")
    assert [m["book"] for m in four.members] == [m["book"] for m in plain.members] and four.guards == plain.guards
    alpha = cond.AdaptiveConductor(DAY, ORDER, "alpha", "conductor_alpha", log_dir="")
    assert [m["book"] for m in alpha.members] == [m["book"] for m in plain.members] + [S.FILL]
    # conductor_four answers every trigger exactly as the account did until 15 Dec
    cb = SimpleNamespace(trades=[{"src": "ts_c20_9y", "pnl_rs": -500.0, "key": KEY, "side": "CE", "rr": "CE", "t_out": NOW - 600}])
    for b in list(S.BOOKS) + ["c20_9y", "fade3x"]:
        for side in ("CE", "PE"):
            pe = {"key": KEY.replace("CE", side), "expiry": EXP, "why": "spot 25000.00", "t": NOW}
            m = {"book": b, "tier": 1}
            want = plain.admit(m, pe, cb, {}, {"now_s": NOW})
            assert four.admit(m, pe, cb, {}, {"now_s": NOW}) == want, (b, side)
    assert "only" in four.admit({"book": S.FILL, "tier": 1}, {"key": KEY, "expiry": EXP}, SimpleNamespace(trades=[]), {}, {"now_s": NOW})


def _pool():
    return {"entries": [{"book": b, "rule": None, "standing": "full", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1}
                        for b in S.BOOKS[:4]]}


def _rig(tmp_path, policy="summit"):
    names = list(S.BOOKS) + ["conductor"]
    bs = {b: paper.Book(b, config.VARIANTS["spot_dc12_t12"], DAY) for b in S.BOOKS}
    bs["conductor"] = paper.Book("conductor", config.VARIANTS["conductor"], DAY)
    os.makedirs(str(tmp_path), exist_ok=True)
    c = cond.AdaptiveConductor(DAY, names, policy, "conductor", pool=_pool(), log_dir=str(tmp_path))
    return bs, c


def _ctx(t, rows, tp=None, **k):
    return dict({"now_s": t, "now_dt": datetime.fromtimestamp(t, config.IST), "fut": 25040.0, "fut_mid": 25040.0, "spot": 25035.0,
                 "advisors": {}, "episode": None, "domino": {}, "regime": {}, "options": rows,
                 "by_key": {o["key"]: o for o in rows}, "summit_tape": tp}, **k)


def _rows(tmp_path):
    p = os.path.join(str(tmp_path), f"conductor_{DAY}.jsonl")
    return [json.loads(x) for x in open(p, encoding="utf-8")] if os.path.exists(p) else []


def _mid_tape(upto):
    return tape(lambda i: 25000.0 + 40.0 * math.sin(i / 700.0), upto=upto)       # no one-minute jump


def test_engine_account_refuses_the_leader_on_low_volatility_and_takes_it_otherwise(tmp_path):
    bs, c = _rig(tmp_path)
    assert [m["book"] for m in c.members] == list(S.BOOKS)
    t0 = ts(10, 30)
    tp = tape(lambda i: 25000.0 + (30.0 if i < 600 else 10.0), upto=t0)         # the day's range is 30, the price sits low in it
    low = _chain(vol=0.12, now=t0)
    o = {r["key"]: r for r in low}[KEY]
    paper.request_entry(bs[S.LEAD], _ctx(t0, low), o, "SPOT brk")
    assert c.step(bs["conductor"], bs, _ctx(t0, low, tp)) is None and "owner" not in bs["conductor"].ctl
    ev = _rows(tmp_path)
    blk = [x for x in ev if x["event"] == "rule_block"]
    assert len(blk) == 1 and "volatility 12.0" in blk[0]["why"] and blk[0]["book"] == S.LEAD
    srow = [x for x in ev if x["event"] == "summit"][-1]
    assert srow["took"] is False and abs(srow["iv"] - 12.0) < 0.05 and srow["missing"] == []
    # the same trigger with the volatility over the line takes the account
    bs, c = _rig(tmp_path / "b")
    ok = _chain(vol=0.16, now=t0)
    o = {r["key"]: r for r in ok}[KEY]
    paper.request_entry(bs[S.LEAD], _ctx(t0, ok), o, "SPOT brk")
    assert c.step(bs["conductor"], bs, _ctx(t0, ok, tp))[0] == "owner"
    srow = [x for x in _rows(tmp_path / "b") if x["event"] == "summit"][-1]
    assert srow["took"] is True and abs(srow["iv"] - 16.0) < 0.05 and srow["day_pos"] < 0.9 and srow["crowd_60"] == [0, 0]
    # ... and at the top of the day's range the call is refused
    bs, c = _rig(tmp_path / "c")
    paper.request_entry(bs[S.LEAD], _ctx(t0, ok), o, "SPOT brk")
    assert c.step(bs["conductor"], bs, _ctx(t0, ok, tape(lambda i: 25000.0 + i / 100.0, upto=t0))) is None
    assert "top tenth" in [x for x in _rows(tmp_path / "c") if x["event"] == "rule_block"][-1]["why"]


def test_engine_account_trades_on_when_readings_are_missing_and_says_so(tmp_path):
    bs, c = _rig(tmp_path)
    t0 = ts(10, 30)
    o = dict(_chain(now=t0)[0], key=KEY, strike=25000.0, rr="CE", bid=149.5, ask=150.5, ltp=150.0)
    ctx = _ctx(t0, [o], None)                                         # no tape, no put quotes: nothing to read
    paper.request_entry(bs[S.LEAD], ctx, o, "SPOT brk")
    assert c.step(bs["conductor"], bs, ctx)[0] == "owner"
    srow = [x for x in _rows(tmp_path) if x["event"] == "summit"][-1]
    assert srow["took"] is True and set(srow["missing"]) == {"iv_line", "high_call"}


def test_engine_account_refuses_and_does_not_crash_when_a_check_breaks(tmp_path, monkeypatch):
    bs, c = _rig(tmp_path)
    t0 = ts(10, 30)
    rows = _chain(vol=0.16, now=t0)
    o = {r["key"]: r for r in rows}[KEY]
    monkeypatch.setattr(S, "chain_iv", lambda *a, **k: 1 / 0)
    paper.request_entry(bs[S.LEAD], _ctx(t0, rows), o, "SPOT brk")
    assert c.step(bs["conductor"], bs, _ctx(t0, rows, _mid_tape(t0))) is None
    blk = [x for x in _rows(tmp_path) if x["event"] == "rule_block"]
    assert len(blk) == 1 and "could not be run (ZeroDivisionError" in blk[0]["why"]


def test_engine_account_applies_the_filler_and_breakout_rules(tmp_path):
    bs, c = _rig(tmp_path)
    t0 = ts(10, 30)
    rows = _chain(vol=0.16, now=t0)
    o = {r["key"]: r for r in rows}[KEY]
    paper.request_entry(bs[S.FILL], _ctx(t0, rows), o, "SPOT pb")
    assert c.step(bs["conductor"], bs, _ctx(t0, rows, _mid_tape(t0))) is None
    assert "filler trades only" in [x for x in _rows(tmp_path) if x["event"] == "rule_block"][-1]["why"]
    # the old account (conductor_four) does not know the filler at all
    four = cond.AdaptiveConductor(DAY, list(bs), "four", "conductor_four", pool=_pool(), log_dir="")
    assert S.FILL not in [m["book"] for m in four.members]
    # a Breakout trigger after a crowd of winners on its side is refused
    bs, c = _rig(tmp_path / "b")
    crowd = paper.Book(S.CROWD_BOOKS[0], config.VARIANTS["spot_dc12_t12"], DAY)
    crowd.trades = [{"rr": "CE", "t_out": t0 - 60 * k, "entry": 100.0, "exit": 110.0} for k in range(1, 11)]
    bs[S.CROWD_BOOKS[0]] = crowd
    paper.request_entry(bs[S.BRK], _ctx(t0, rows), o, "NOISE brk")
    assert c.step(bs["conductor"], bs, _ctx(t0, rows, _mid_tape(t0))) is None
    assert "already won (10 of 10)" in [x for x in _rows(tmp_path / "b") if x["event"] == "rule_block"][-1]["why"]


def _enter(bs, c, book, t0, rows, tp):
    o = {r["key"]: r for r in rows}[KEY]
    paper.request_entry(bs[book], _ctx(t0, rows), o, "NOISE brk")
    assert c.step(bs["conductor"], bs, _ctx(t0, rows, tp))[0] == "owner"
    assert paper.try_fill_entry(bs[book], _ctx(t0 + 1, rows))[0]
    assert c.step(bs["conductor"], bs, _ctx(t0 + 1, rows, tp))[0] == "entry"
    return bs["conductor"].pos["entry"]


def _bump(rows, bid, age=0.3):
    return [dict(r, bid=bid, ask=bid + 1.0, ltp=bid + 0.5, age=age) if r["key"] == KEY else r for r in rows]


def test_the_two_oclock_exit_sells_at_plus_three_from_minute_five(tmp_path):
    bs, c = _rig(tmp_path)
    t0 = ts(14, 10)
    rows = _chain(vol=0.16, now=t0)
    tp = _mid_tape(t0)
    e = _enter(bs, c, S.BRK, t0, rows, tp)
    t_in = bs["conductor"].pos["t_in"]
    up = _bump(rows, round(e * 1.05, 2))
    assert c.step(bs["conductor"], bs, _ctx(t_in + 299, up, tp)) is None and bs["conductor"].pos          # before minute 5
    assert c.step(bs["conductor"], bs, _ctx(t_in + 300, _bump(rows, e * 1.029), tp)) is None              # under 3 %
    assert c.step(bs["conductor"], bs, _ctx(t_in + 301, _bump(rows, e * 1.05, age=config.EXIT_QUOTE_STALE_S + 1), tp)) is None   # an old quote
    assert c.step(bs["conductor"], bs, _ctx(t_in + 302, up, tp, blackout={"on": True})) is None           # never in a blackout
    torn = [dict(r, ask=r["bid"] - 2.0) if r["key"] == KEY else r for r in up]
    assert c.step(bs["conductor"], bs, _ctx(t_in + 303, torn, tp)) is None and bs["conductor"].pos        # a bid over the ask
    from types import SimpleNamespace
    depth = SimpleNamespace(snap=dict(depth_ns=[round((t_in + 304)*1e9)]*len(up),
                                      bpx=[[r["bid"]] for r in up], bq=[[100000]]*len(up)))
    r = c.step(bs["conductor"], bs, _ctx(t_in + 304, up, tp, _m=depth))
    assert r[0] == "exit" and r[1]["reason"].startswith("SUMMIT take") and r[1]["exit"] == round(e * 1.05, 2) and r[1]["summit_take"]
    assert bs["conductor"].pos is None and bs["conductor"].trades[-1]["pnl_rs"] > 0 and bs["conductor"].trades[-1]["src"] == S.BRK
    assert bs[S.BRK].pos is not None                                 # the book keeps its own trade
    # the book's own later exit is not the account's any more
    paper.close_trade(bs[S.BRK], _ctx(t_in + 600, rows), 1.0, "STOP", {r["key"]: r for r in rows}[KEY])
    assert c.step(bs["conductor"], bs, _ctx(t_in + 600, rows, tp)) is None and len(bs["conductor"].trades) == 1
    ev = [x["event"] for x in _rows(tmp_path) if x["event"] not in ("flat", "summit")]
    assert ev == ["owner", "entry", "exit"]


def test_the_exit_leaves_morning_trades_and_alpha_alone(tmp_path):
    bs, c = _rig(tmp_path)
    t0 = ts(13, 50)
    rows = _chain(vol=0.16, now=t0)
    tp = _mid_tape(t0)
    e = _enter(bs, c, S.BRK, t0, rows, tp)
    t_in = bs["conductor"].pos["t_in"]
    assert c.step(bs["conductor"], bs, _ctx(t_in + 1200, _bump(rows, e * 1.2), tp)) is None and bs["conductor"].pos     # entered 13:50
    bs, c = _rig(tmp_path / "a", "alpha")
    t0 = ts(14, 10)
    rows = _chain(vol=0.16, now=t0)
    e = _enter(bs, c, S.BRK, t0, rows, tp)
    t_in = bs["conductor"].pos["t_in"]
    assert c.step(bs["conductor"], bs, _ctx(t_in + 600, _bump(rows, e * 1.2), tp)) is None and bs["conductor"].pos      # alpha has no such exit
    # the account follows the book's own exit as before
    o = {r["key"]: r for r in rows}[KEY]
    paper.close_trade(bs[S.BRK], _ctx(t_in + 700, rows), o["bid"], "STOP", o)
    assert c.step(bs["conductor"], bs, _ctx(t_in + 700, rows, tp))[0] == "exit"


def test_after_the_exit_the_cheaper_rule_sees_the_accounts_own_sale(tmp_path):
    bs, c = _rig(tmp_path)
    t0 = ts(14, 10)
    rows = _chain(vol=0.16, now=t0)
    tp = _mid_tape(t0)
    e = _enter(bs, c, S.BRK, t0, rows, tp)
    t_in = bs["conductor"].pos["t_in"]
    sold = round(e * 1.05, 2)
    from types import SimpleNamespace
    up = _bump(rows, sold)
    depth = SimpleNamespace(snap=dict(depth_ns=[round((t_in + 300)*1e9)]*len(up),
                                      bpx=[[r["bid"]] for r in up], bq=[[100000]]*len(up)))
    assert c.step(bs["conductor"], bs, _ctx(t_in + 300, up, tp, _m=depth))[0] == "exit"
    o = {r["key"]: r for r in rows}[KEY]
    paper.close_trade(bs[S.BRK], _ctx(t_in + 400, rows), o["bid"], "STOP", o)
    t1 = t_in + 900
    cheap = _bump(rows, sold - 5.0)
    paper.request_entry(bs[S.BRK], _ctx(t1, cheap), {r["key"]: r for r in cheap}[KEY], "NOISE brk")
    assert c.step(bs["conductor"], bs, _ctx(t1, cheap, tp)) is None
    assert "the account last sold it at" in [x for x in _rows(tmp_path) if x["event"] == "rule_block"][-1]["why"]


def test_offline_twin_gives_the_engines_answer(monkeypatch):
    t0 = ts(14, 30)
    monkeypatch.setattr(S, "offline_tape", lambda day: _mid_tape(t0))
    monkeypatch.setattr(S, "offline_iv", lambda *a: 16.0)
    t = {"key": KEY.replace("CE", "PE"), "expiry": EXP, "strike": 25000.0, "rr": "PE", "t_in": t0 + 1, "entry": 100.0, "why": "spot 25000.00"}
    for pol, want in (("summit", "no put from 14:00"), ("alpha", None)):
        got = cond.offline_admit(pol)(t0, {"book": S.LEAD, "tier": 1}, t, [], {})
        assert (want in got) if want else got is None
    assert "only" in cond.offline_admit("summit")(t0, {"book": "fade3x", "tier": 1}, t, [], {})
    assert "filler trades only" in cond.offline_admit("alpha")(t0, {"book": S.FILL, "tier": 1}, dict(t, rr="CE", key=KEY), [], {})


def test_a_summit_account_that_cannot_be_built_leaves_the_plain_account_trading(monkeypatch):
    """15 Dec (owner: no market-hour surprises): a fault at day start never leaves the day without an account."""
    real = cond.AdaptiveConductor.__init__

    def broken(self, day, order, policy, name=None, **kw):
        if policy == "summit":
            raise RuntimeError("summit broke")
        real(self, day, order, policy, name, **kw)
    monkeypatch.setattr(cond.AdaptiveConductor, "__init__", broken)
    acc = cond.live_conductor(DAY, ORDER, log_dir="")
    assert type(acc) is cond.Conductor and "summit broke" in acc.summit_fault
    assert [m["book"] for m in acc.members]                              # it has its pool and can trade
    ok = cond.live_conductor("2026-12-15", ORDER, log_dir="")
    assert type(ok) is cond.Conductor and not getattr(ok, "summit_fault", None)


def test_an_outage_across_a_restart_is_a_hole_the_look_back_rules_skip(tmp_path):
    """16 Dec (review): the engine was down 10:40-10:50. The saved tape is read back and the missing seconds are filled
    flat; a rule that looks back across them is skipped and says so, and rules from before the hole still work."""
    f = str(tmp_path / "summit")
    t = tape(lambda i: 25000.0, upto=ts(10, 40))
    assert t.save(f) and t.whole()
    t2 = S.Tape(DAY)
    assert t2.load(f) and t2.load_error is None
    t2.add(ts(10, 50), 25060.0)                                      # first price after the restart: +60 across the outage
    assert t2.holes == [[t2.idx(ts(10, 40)) + 1, t2.idx(ts(10, 50)) - 1]] and not t2.whole() and t2.hole_s() == 599
    for sec in range(int(ts(10, 50)) + 1, int(ts(10, 52)) + 1):
        t2.add(sec, 25060.0)
    now = ts(10, 52)
    assert not t2.known(now, 900) and t2.known(now, 60) and t2.known(ts(10, 30), 900)
    facts = {}
    assert no(S.PULL, "PE", env=Env(t2), now=now, facts=facts) is None and "against" in facts["missing"]
    facts = {}
    assert no(S.BRK, "CE", env=Env(t2), now=now, facts=facts) is None and "jump" in facts["missing"]
    facts = {}
    assert no(S.LEAD, "CE", env=Env(t2), now=now, facts=facts) is None and "high_call" in facts["missing"]
    # sixteen minutes on, the 15-minute look-back is clear of the hole and the rule reads again
    for sec in range(int(now) + 1, int(ts(11, 6)) + 1):
        t2.add(sec, 25030.0 if sec > ts(11, 5) else 25060.0)
    facts = {}
    assert t2.known(ts(11, 6), 900)
    assert "against" in (no(S.PULL, "CE", env=Env(t2), now=ts(11, 6), facts=facts) or "") and "against" not in facts.get("missing", [])
    # the holes survive a second restart, and a day with a long outage is left out of the quiet-start average
    assert t2.save(f)
    t3 = S.Tape(DAY)
    assert t3.load(f) and t3.holes == t2.holes
    assert S.read_ranges(f)[DAY]["hole_s"] == 599
    json.dump({"2026-12-14": {"range": 90.0, "upto": 22500, "from_open": True, "hole_s": 599},
               "2026-12-15": {"range": 120.0, "upto": 22500, "from_open": True, "hole_s": 40}}, open(os.path.join(f, "ranges.json"), "w"))
    assert S.prev_ranges(f, DAY) == [120.0]
    # a short gap in the quotes while the engine is running is not an outage: filled flat, as the study's tape was
    t4 = tape(lambda i: 25000.0, upto=ts(10, 0))
    t4.add(ts(10, 5), 25010.0)
    assert t4.whole()
    # the copy the saving thread writes is the same tape, and adding to the original does not touch it
    cp = t2.snapshot()
    t2.add(ts(11, 7), 1.0)
    assert cp.k == t2.k - 60 and cp.holes == t3.holes and cp.at(ts(11, 6)) == 25030.0
    # a file that is there but unreadable says why (the engine reads it again before giving up)
    with open(os.path.join(f, S.TAPE_FILE), "wb") as fh:
        fh.write(b"junk")
    bad = S.Tape(DAY)
    assert not bad.load(f) and bad.load_error
    assert not S.Tape(DAY).load(str(tmp_path / "nowhere")) and S.Tape(DAY).holes == []


def test_the_account_keeps_todays_refusals_for_the_screen_and_reads_them_back(tmp_path):
    """16 Dec (owner: "I don't see any leader getting fired"): every refused signal is kept (time, book, side, strike,
    why) for the account panel; the same refusal on the next steps is one line; a restart reads the day's log back."""
    d = str(tmp_path)
    a = cond.live_conductor(DAY, ORDER, log_dir=d)
    assert a.refused == []
    ctx = {"now_s": NOW, "now_dt": datetime.fromtimestamp(NOW, config.IST)}
    key = f"NIFTY|OPT|{EXP}|25850|PE"
    a._log(ctx, "rule_block", book=S.LEAD, rule=None, key=key, why="summit: the Leader's option volatility 13.39 is under 15.0")
    a._log(dict(ctx, now_s=NOW + 1), "rule_block", book=S.LEAD, rule=None, key=key, why="summit: the Leader's option volatility 13.39 is under 15.0")
    a._log(dict(ctx, now_s=NOW + 2), "summit", book=S.LEAD)
    a._log(dict(ctx, now_s=NOW + 90), "rule_block", book=S.BRK, rule=None, key=f"NIFTY|OPT|{EXP}|25800|CE", why="summit: quiet start")
    assert [(r["book"], r["side"], r["strike"]) for r in a.refused] == [(S.LEAD, "PE", "25850"), (S.BRK, "CE", "25800")]
    assert a.refused[0]["time"] == "11:00:00" and "13.39" in a.refused[0]["why"]
    assert [r["event"] for r in a.recent] == ["rule_block", "rule_block", "rule_block"]      # the check's own row is not an event
    a._flush()
    b = cond.live_conductor(DAY, ORDER, log_dir=d)                        # the engine restarts
    assert [(r["book"], r["side"]) for r in b.refused] == [(S.LEAD, "PE"), (S.BRK, "CE")]
    a._note_refused(None); a._note_refused({"key": 5})                    # never raises
    assert cond.live_conductor(DAY, ORDER, log_dir="").refused == []


def test_the_owner_switched_the_volatility_rule_off_for_the_live_account_from_16_dec(monkeypatch):
    """16 Dec 13:40 (owner: "Switch it off"): from that day the live summit account no longer refuses the Leader on low
    volatility; every other rule stays; earlier days, the study and conductor_alpha keep it."""
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {"iv_line": "2026-12-16"})
    live = S.rules_for("summit", DAY)
    assert "iv_line" not in live and len(live) == len(S.SUMMIT_RULES) - 1 and set(S.SUMMIT_RULES) - set(live) == {"iv_line"}
    assert S.rules_for("summit", "2026-12-15") == S.SUMMIT_RULES and S.rules_for("alpha", DAY) == S.ALPHA_RULES
    low = Env(iv=13.4)
    assert "volatility" in no(S.LEAD, "PE", env=low, rules=S.SUMMIT_RULES)            # the rule itself still refuses
    assert no(S.LEAD, "PE", env=low, rules=live) is None                            # the live account takes the trade
    assert "volatility" in no(S.LEAD, "PE", env=low, rules=S.rules_for("alpha", DAY))
    assert any("switched OFF" in x and "iv_line" in x for x in S.describe("summit", DAY))
    assert not any("switched OFF" in x for x in S.describe("summit", "2026-12-15"))
