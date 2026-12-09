"""Closing Auction Session test (D-094): python tests/test_cas.py  (numpy only)."""
import json
import os
import sys
import tempfile

os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="apex_test_cas_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime  # noqa: E402

from apex import config  # noqa: E402
config.FILL_NEXT_PRINT = False   # D-126: these suites test the exit/entry logic itself on same-step fills; D-126 has its own suite
from apex.engine import learning, paper  # noqa: E402


def _dt(h, m, s=0):
    return datetime(2026, 10, 21, h, m, s, tzinfo=config.IST)


def test_clock_is_the_production_clock_and_validates():
    """6 Dec (owner): entries to 15:30, flatten 15:40 from 7 Dec; sessions before it keep 15:15 / 15:25."""
    assert config.MARKET_CLOSE == (15, 45)          # NSE F&O close from 7 Dec 2026 (15:40 from 3 Aug)
    assert config.LAST_ENTRY == (15, 30) and config.FLATTEN_AT == (15, 40) and not config.CAS_TEST
    assert config.last_entry("2026-12-04") == (15, 15) and config.flatten_at("2026-12-04") == (15, 25)
    assert config.last_entry("2026-12-07") == (15, 30) and config.flatten_at("2026-12-07") == (15, 40)
    assert config.flatten_at("2026-12-08", expiring=True) == (15, 25) < config.EXPIRY_CLOSE
    assert config.validate() == []


def test_the_cas_test_clock_still_validates_with_its_flag():
    old = (config.LAST_ENTRY, config.FLATTEN_AT, config.CAS_TEST)
    try:
        config.LAST_ENTRY, config.FLATTEN_AT, config.CAS_TEST = (15, 35), (15, 42), True    # inside the 15:30 auction
        assert config.validate() == []
        config.CAS_TEST = False                      # the flag must follow the clock
        assert any("CAS_TEST" in b for b in config.validate())
    finally:
        config.LAST_ENTRY, config.FLATTEN_AT, config.CAS_TEST = old


def test_session_phases():
    want = [((9, 0), "PRE"), ((9, 15), "CTS"), ((15, 14, 59), "CTS"), ((15, 15), "CAS-ENTRY"),
            ((15, 29, 59), "CAS-ENTRY"), ((15, 30), "CAS-MATCH"), ((15, 35), "POST"), ((15, 40), "CLOSED")]
    for t, ph in want:
        assert config.session_phase(_dt(*t)) == ph, (t, ph)


def test_entry_window_runs_to_1515_and_flatten_at_1525():
    b = paper.Book("m2.0_s0.5", config.VARIANTS["m2.0_s0.5"], "2026-10-21")
    ctx = {"domino": {"dir": 1}, "episode": None, "advisors": {}, "blackout": {"on": False}}
    assert paper.evaluate_entry(b, dict(ctx, now_dt=_dt(15, 14, 59)), [])[1] != "outside entry window"
    assert paper.evaluate_entry(b, dict(ctx, now_dt=_dt(15, 15)), [])[1] == "outside entry window"
    opt = {"id": 5, "key": "k", "strike": 25150, "rr": "CE", "expiry": "2026-10-27", "ltp": 150.0}
    c = {"now_s": 0, "now_dt": _dt(15, 10), "fut": 25200.0, "advisors": {},
         "episode": {"id": 1, "dir": 1, "type": "BASKET-LED"}}
    paper.open_trade(b, c, opt, "t")
    assert b.pos["phase_in"] == "CTS"
    q = dict(opt, ltp=151.0, age=0.1)
    base = dict(c, by_id={5: q}, by_key={"k": q}, domino={"S_up": 0, "S_dn": 0, "z": 0}, fut_age=0.1)
    assert paper.check_exit(b, dict(base, now_dt=_dt(15, 24, 59), now_s=100)) is None
    t = paper.check_exit(b, dict(base, now_dt=_dt(15, 25), now_s=200))
    assert t and t["reason"] == "TIME (15:25 flatten)" and t["phase_out"] == "CAS-ENTRY"


def test_cas_trades_kept_on_file_but_not_evidence():
    tr = lambda ti, ph, r: {"pnl_pts": r, "pnl_rs": r, "ret_pct": r, "reason": "STOP", "time_in": ti, "phase_in": ph}
    rows = [{"day": "2026-10-21", "book": "m2.0_s0.5",
             "trades": [tr("10:00:00", "CTS", 5.0), tr("15:20:00", "CAS-ENTRY", -40.0),
                        {"pnl_pts": 1, "pnl_rs": 1, "ret_pct": 2.0, "reason": "TIME", "time_in": "15:16:00"}]}]
    os.makedirs(os.path.dirname(learning.DAYS), exist_ok=True)
    with open(learning.DAYS, "w") as f:
        f.write("\n".join(json.dumps(r) for r in rows) + "\n")
    ev = learning._load_days()["m2.0_s0.5"]["2026-10-21"]
    assert [t["ret_pct"] for t in ev] == [5.0]          # legacy row without phase_in: by time_in
    allr = learning._load_days(include_cas=True)["m2.0_s0.5"]["2026-10-21"]
    assert len(allr) == 3
    lines = "\n".join(learning.cas_lines(learning._load_days(include_cas=True)))
    assert "study only" in lines and "| m2.0_s0.5 | 2 |" in lines


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)


# ── 7 Dec 2026: the revised Closing Auction Session framework ────────────────────────────────────────────────────────
def _d2(h, m, s=0, day=7):
    return datetime(2026, 12, day, h, m, s, tzinfo=config.IST)


def test_revised_clock_from_7_dec():
    """Cash continuous to 15:30, auction 15:30-15:40, matching 15:40-15:45, derivatives to 15:45."""
    assert config.MARKET_CLOSE == (15, 45) and config.EXPIRY_CLOSE == (15, 30)
    want = [((9, 15), "CTS"), ((15, 15), "CTS"), ((15, 29, 59), "CTS"), ((15, 30), "CAS-ENTRY"),
            ((15, 39, 59), "CAS-ENTRY"), ((15, 40), "CAS-MATCH"), ((15, 44, 59), "CAS-MATCH"), ((15, 45), "CLOSED")]
    for t, ph in want:
        assert config.session_phase(_d2(*t)) == ph, (t, ph)
    assert config.session_clock("2026-12-04")["cas_start"] == (15, 15)       # the last day of the first framework
    assert config.session_clock("2026-12-04")["close"] == (15, 40)
    assert config.session_clock("2026-12-07")["cas_start"] == (15, 30)
    assert config.session_clock(None)["close"] == (15, 45)


def test_expiring_weekly_rolls_off_at_1530_from_7_dec():
    """Tuesday 8 Dec 2026 is the first expiry under the new rule: the expiring contract stops at 15:30."""
    e = _d2(0, 0, day=8).date()
    assert config.weekly_expiries(_d2(15, 29, 59, day=8))[0] == e
    assert config.weekly_expiries(_d2(15, 30, day=8))[0] != e
    old = datetime(2026, 12, 1, 15, 35, tzinfo=config.IST)                   # the Tuesday before: traded to 15:40
    assert config.weekly_expiries(old)[0] == old.date()
    assert config.weekly_expiries(old.replace(minute=40))[0] != old.date()


def test_day_close_is_the_last_print_before_the_auction():
    from apex.engine.daystate import DayState
    a, b = DayState("2026-12-04"), DayState("2026-12-07")
    for ds in (a, b):
        ds.add(0, 26000.0, config.mins((15, 10)))
        ds.add(1, 26050.0, config.mins((15, 20)))
        ds.add(2, 26500.0, config.mins((15, 32)))
    assert a.close == 26000.0 and b.close == 26050.0


def test_old_trades_keep_their_auction_label():
    assert learning.is_cas_trade({"time_in": "15:20:00"})                    # no phase: a row from the 15:15 era
    assert learning.is_cas_trade({"time_in": "15:20:00", "phase_in": "CAS-ENTRY"})
    assert not learning.is_cas_trade({"time_in": "15:20:00", "phase_in": "CTS"})   # 7 Dec on: 15:20 is continuous


def test_entries_to_1530_and_flatten_1540_from_7_dec():
    b = paper.Book("m2.0_s0.5", config.VARIANTS["m2.0_s0.5"], "2026-12-07")
    ctx = {"domino": {"dir": 1}, "episode": None, "advisors": {}, "blackout": {"on": False}}
    assert paper.evaluate_entry(b, dict(ctx, now_dt=_d2(15, 29, 59)), [])[1] != "outside entry window"
    assert paper.evaluate_entry(b, dict(ctx, now_dt=_d2(15, 30)), [])[1] == "outside entry window"
    for exp, hm_ok, hm_out, why in (("2026-12-15", (15, 39, 59), (15, 40), "TIME (15:40 flatten)"),
                                     ("2026-12-07", (15, 24, 59), (15, 25), "TIME (15:25 flatten)")):
        b = paper.Book("m2.0_s0.5", config.VARIANTS["m2.0_s0.5"], "2026-12-07")
        opt = {"id": 5, "key": "k", "strike": 25150, "rr": "CE", "expiry": exp, "ltp": 150.0, "delta": 0.95}
        c = {"now_s": 0, "now_dt": _d2(14, 30), "fut": 25200.0, "advisors": {},
             "episode": {"id": 1, "dir": 1, "type": "BASKET-LED"}}
        paper.open_trade(b, c, opt, "t")
        q = dict(opt, ltp=151.0, age=0.1)
        base = dict(c, by_id={5: q}, by_key={"k": q}, domino={"S_up": 0, "S_dn": 0, "z": 0}, fut_age=0.1)
        assert paper.check_exit(b, dict(base, now_dt=_d2(*hm_ok), now_s=100)) is None, exp
        t = paper.check_exit(b, dict(base, now_dt=_d2(*hm_out), now_s=200))
        assert t and t["reason"] == why, (exp, t and t["reason"])
