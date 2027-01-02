"""1 Jan 2027: the nightly count of the two leads on when the live books fail (research/box1jan/count_leads.py)."""
import os, sys
import json
from datetime import datetime
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "research", "box1jan"), os.path.join(ROOT, "research")]
import count_leads as C


def path(points, n=2400):
    r = np.interp(np.arange(n), list(points), list(points.values())); return r - .1, r + .1, r


def test_a_dip_that_recovers_is_a_loss_today_and_a_win_with_more_room():
    b, a, r = path({0: 100, 60: 85, 600: 145, 2399: 145})
    assert C.sell(b, a, r, 10, 20, 100) < -9 and C.sell(b, a, r, 20, 40, 100) > 38


def test_a_straight_fall_costs_twice_as_much_with_more_room():
    b, a, r = path({0: 100, 300: 50, 2399: 50})
    assert -12 < C.sell(b, a, r, 10, 20, 100) < -10 and -22 < C.sell(b, a, r, 20, 40, 100) < -20


def test_the_stop_is_measured_from_the_books_own_entry_price():
    b, a, r = path({0: 104, 60: 93, 600: 125, 2399: 125})      # 10.6 % below the first price seen, 7 % below the entry
    assert C.sell(b, a, r, 10, 20, 100) > 14


def test_sold_after_thirty_minutes_and_missing_prices_are_unknown():
    b, a, r = path({0: 100, 1800: 103, 2399: 150})
    assert 2 < C.sell(b, a, r, 10, 20, 100) < 3.1
    assert np.isnan(C.sell(b * np.nan, a, r, 10, 20, 100))


def test_nothing_is_decided_before_thirty_trades():
    assert "NOT SETTLED" in C.expiry([-10.] * 29, [5.] * 29)[-1] and "PASS" in C.expiry([-10.] * 30, [5.] * 30)[-1]
    assert "FAIL" in C.expiry([-10.] * 30, [-20.] * 29 + [900.])[-1]       # one lucky trade is not enough
    assert "NOT SETTLED" in C.vix([-9.] * 29, [1.])[-1] and "PASS" in C.vix([-9.] * 30, [1.])[-1] and "FAIL" in C.vix([9.] * 30, [])[-1]
    assert len(C.expiry([], [])) == 1 and len(C.vix([], [])) == 1


def test_the_nightly_list_has_it():
    import nightly_all as NA
    s = next(s for s in NA.STEPS if s[0] == "leads_1jan"); assert os.path.exists(os.path.join(ROOT, s[1]))


def test_two_counts_share_a_days_prices(tmp_path, monkeypatch):
    """The second count asks for another option: the saved file is open, must be replaced, and keeps the first one's."""
    sys.path.insert(0, os.path.join(ROOT, "research", "loss30")); import count_checks as K
    asked = []
    def day_(a):
        day, keys = a; asked.append(keys); k = ["NIFTY|SPOT"] + [x for x in keys if x != "NIFTY|SPOT"]
        np.savez(os.path.join(K.X.H, "px", f"{day}.npz"), a=np.zeros((len(k), 3, 4)), keys=np.array(k), base=5)
    monkeypatch.setattr(K, "H", tmp_path); monkeypatch.setattr(K.X, "parts", lambda d: True); monkeypatch.setattr(K.X, "day_", day_)
    K.prices("2099-01-01", {"A"}); K.prices("2099-01-01", {"B"}); K.prices("2099-01-01", {"A"}); K.prices("2099-01-01", {"B"})
    assert asked == [["A"], ["A", "B"]]


def test_sale_cannot_slide_past_exact_second_or_clamp_to_an_early_end():
    r = np.array([100., 80., 71., 180.])
    a = np.full(4, 100.)
    b = r.copy()
    assert np.isclose(C.sell(b, a, r, 20, 40, 100.), -29.3)
    b[2] = np.nan
    assert np.isnan(C.sell(b, a, r, 20, 40, 100.))
    assert np.isnan(C.sell(r[:2], a, r, 20, 40, 100.))
    assert np.isnan(C.sell(a, a, a, 20, 40, 100.))
    assert np.isnan(C.sell(a, a, a, 20, 40, 0.))
    assert np.isclose(C.sell(r, a, r, 20, 40, 100., flatten=1), -20.3)


def test_rule_gaps_before_trigger_block_the_count_but_later_gaps_do_not():
    r = np.full(20, 100.)
    r[10] = 140.
    r[12:] = np.nan
    assert np.isclose(C.sell(r, r, r, 20, 40, 100.), -.30)
    r[2:9] = np.nan
    assert np.isnan(C.sell(r, r, r, 20, 40, 100.))


def test_expiry_price_is_capped_at_book_flatten_and_broken_quotes_are_explicit():
    day = "2099-01-01"
    t = int(datetime.fromisoformat(day + "T14:59:57+05:30").timestamp())
    trade = dict(t_in=t, t_out=t + 2, key="K", entry=100)
    first = 6 * 3600 - 3
    q = np.tile([100., 99., 50., 100., 50.], (1, first + 12, 1))
    q[0, first+3, 1] = 77.
    cache = q, ["K"], t-first
    measured = C.measure(day, "E", trade, cache)
    assert np.isclose(measured["original"], -1.3) and np.isclose(measured["wider"], -23.3)
    for change in (dict(t_in=t-first-1), dict(t_out=t+12), dict(key="missing")):
        assert "missing" in C.measure(day, "E", {**trade, **change}, cache)
    assert "missing" in C.measure(day, "E", trade, (q, ["K"], t-first+1))
    assert "missing" in C.measure(day, "E", trade, (q[:, :0], ["K"], t-first))
    for bad in [0., np.nan, np.inf, 101.]:
        q[0, first+2, 1] = bad
        assert "missing" in C.measure(day, "E", trade, cache)
    q[0, first+2, 1] = 99.
    for offset, column in ((0, 1), (0, 4), (2, 3), (3, 3), (3, 2)):
        original = q[0, first+offset, column]
        q[0, first+offset, column] = np.nan
        assert "missing" in C.measure(day, "E", trade, cache)
        q[0, first+offset, column] = original


def test_full_unpriced_cohorts_are_terminal_and_never_backfilled():
    rows = [dict(group="E", t=i, missing="gap") for i in range(30)]
    highs = [dict(group="V", vix=15., original=-1., t=i) for i in range(29)]
    low = dict(group="V", vix=14., missing="gap")
    extra = [dict(group="E", original=-1., wider=1.), dict(group="V", vix=15., original=-1.)]
    assert "INCONCLUSIVE" not in C.summarize([*rows[:29], *highs, low], {})
    frozen = {}
    text = C.summarize([*rows, *highs, low, dict(group="V", vix=15., missing="gap"), *extra], frozen)
    assert "INCONCLUSIVE: cohort full, 30 missing" in text
    assert "INCONCLUSIVE: cohort full, 1 missing" in text
    assert "NOT SETTLED" not in text and "PASS" not in text and "FAIL" not in text
    assert frozen["E"] == rows and len(frozen["V"]) == 31
    assert C.summarize(extra * 30, frozen) == text


def test_first_30_slots_precede_price_filter_and_settled_results_are_pinned():
    rows = [dict(group="E", t=i, original=-1., wider=1.) for i in range(31)]
    low = dict(group="V", original=9., vix=14.82)
    hi = [dict(group="V", t=i, original=-1., vix=14.83) for i in range(31)]
    frozen = {}
    text = C.summarize([dict(group="E", missing="gap"), *rows, low,
                        dict(group="V", missing="unclassified VIX"), *hi], frozen)
    assert set(frozen) == {"E", "V"} and "PASS" not in text and "29 of 30" in text
    assert "INCONCLUSIVE: first 30 cannot be identified" in text
    assert C.summarize([*rows, low, *hi], frozen) == text
    frozen = {}
    text = C.summarize([*rows, low, *hi], frozen)
    assert text.count("PASS") == 2 and "1 at or below" in text
    assert frozen["E"] == rows[:30] and frozen["V"] == [low, *hi[:30]]
    assert C.summarize([dict(group="E", missing="gap")], frozen) == text


def test_legacy_cache_cannot_pass_off_carried_sides_as_real(tmp_path, monkeypatch):
    import count_checks as K
    monkeypatch.setattr(K, "H", tmp_path)
    monkeypatch.setattr(K.X, "parts", lambda d: [])
    path = tmp_path / "2099-01-01.npz"
    q = np.ones((1, 20, 5))
    seen = np.ones_like(q, bool)
    seen[0, 3, 1] = False
    np.savez(path, keys=["K"], a=q, base=0, age=np.zeros((1, 20)))
    assert K.prices(path.stem, {"K"}, observed_only=True) is None
    np.savez(path, keys=["K"], a=q, base=0, observed=seen)
    assert np.isnan(K.prices(path.stem, {"K"}, observed_only=True)[0][0, 3, 1])
    assert K.prices(path.stem, {"K"})[0][0, 3, 1] == 1.


def test_counter_uses_chronological_unique_trades_and_pending_rows(tmp_path):
    day = "2099-01-01"
    t = int(datetime.fromisoformat(day + "T10:00:00+05:30").timestamp())
    trade = dict(t_in=t, t_out=t+2, key="K", weather_trig={"vix":15.})
    other = dict(trade, t_in=t+10, t_out=t+12)
    folder = tmp_path / "paper"
    folder.mkdir()
    (folder / f"{day}.json").write_text(json.dumps({"spot_orb45": {"trades": [other, trade, trade]}}))
    calls = []
    def missing(day, keys, *, observed_only):
        calls.append((day, keys, observed_only))
    r = list(C.rows(day, day, missing, tmp_path, {}))
    assert [row["t"] for row in r] == [t, t+10]
    assert calls == [(day, {"K"}, True)] and all("missing" in row for row in r)


def test_earlier_readings_are_immune_to_later_outcomes_and_spot_prices():
    from research.box1jan import load, when
    trade = dict(o=101, ret=-10.)
    assert when.previous_loss([trade], 100) == when.previous_loss([trade], 101) == 0
    assert when.previous_loss([trade], 102) == 1
    assert np.isnan(when.previous_loss([trade, dict(o=101, ret=1.)], 102))
    morning = np.full(120, 24000.)
    assert np.array_equal(load.clean_forward(np.r_[morning, np.full(300, 29000.)])[:120], morning)
    assert np.isnan(load.clean_forward(np.r_[morning, 29000.])[-1])


def test_minute_exit_proxy_ignores_bars_past_deadline_and_excludes_broken_pairs():
    from research.box1jan import noise
    bars = np.zeros((32, 3))
    trade = dict(i=15, bar=bars, ret=7.)
    bars[30, 0] = 25.  # would include 45 seconds past the deadline
    assert np.isclose(noise.walk(trade, 20, 10, 30), -.51)
    assert np.isclose(noise.walk(dict(trade, w={}), 20, 10, 30), -.50)
    bars[1] = np.nan
    assert np.isnan(noise.walk(trade, 20, 10, 30))
    a, b = noise.paired([3., np.nan, 2.], [np.nan, 1., 5.])
    assert a.tolist() == [2.] and b.tolist() == [5.]


def test_stall_proxy_cannot_use_the_rest_of_the_deadline_minute():
    from research.box1jan import noise
    bars = np.zeros((10, 3))
    trade = dict(i=17, o=590, ret=18., bar=bars)
    bars[5] = [90., -40., 50.]  # crosses 05:17, unknown at decision
    assert noise.stall(trade, 5, 3, 'best', .51) == -.51
    assert noise.stall(trade, 5, 3, 'now', .51) == -.51
    bars[2, 0] = np.nan
    assert np.isnan(noise.stall(trade, 5, 3, 'best', .51))
    assert noise.stall(trade, 5, 3, 'now', .51) == -.51
    assert noise.stall(dict(trade, o=317), 5, 3, 'best', .51) == 18.


def test_missing_first_minute_cannot_use_session_close_for_greeks():
    from research.box1jan import greek, load
    c = np.full(375, 100.)
    s = np.full(375, 25000.)
    for m in (-1, 0, 376):
        assert greek.one(c, c, s, 25000, '2027-01-05', '2027-01-04', m, 'CE', 15) is None
    assert load.facts(s, s, s, s, 376, 'PE') is None
    c[9] = np.nan
    assert load.facts(s, s, s, c, 10, 'CE') is None


def test_nightly_freeze_survives_restart_changing_source_and_missing_cache(tmp_path, monkeypatch):
    import count_checks as K
    day = "2099-01-01"
    base = int(datetime.fromisoformat(day + "T09:00:00+05:30").timestamp())
    paper = tmp_path / "paper"
    paper.mkdir()
    trades = [dict(key="K", t_in=base + 1000 + 4*i, t_out=base + 1002 + 4*i,
                   weather_trig={"vix": 15.}) for i in range(30)]
    dayfile = paper / f"{day}.json"
    dayfile.write_text(json.dumps({"spot_orb45": {"trades": trades}}))
    cache = tmp_path / "cache"
    cache.mkdir()
    q = np.tile([100., 97., 50., 100., 50.], (1, 1200, 1))
    np.savez(cache / f"{day}.npz", keys=["K"], a=q, base=base, observed=np.ones_like(q, bool))
    monkeypatch.setattr(K, "DATA", tmp_path)
    monkeypatch.setattr(K, "H", cache)
    C.main(day)
    report = tmp_path / "learning/leads_1jan.md"
    assert "PASS" in report.read_text()
    expected = report.read_bytes()
    dayfile.write_text("{}")
    C.main(day)
    assert report.read_bytes() == expected
