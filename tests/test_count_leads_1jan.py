"""1 Jan 2027: the nightly count of the two leads on when the live books fail (research/box1jan/count_leads.py)."""
import os, sys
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
        np.savez(os.path.join(str(tmp_path), "px", f"{day}.npz"), a=np.zeros((len(k), 3, 4)), keys=np.array(k), base=5)
    monkeypatch.setattr(K, "H", tmp_path); monkeypatch.setattr(K.X, "parts", lambda d: True); monkeypatch.setattr(K.X, "day_", day_)
    K.prices("2099-01-01", {"A"}); K.prices("2099-01-01", {"B"}); K.prices("2099-01-01", {"A"}); K.prices("2099-01-01", {"B"})
    assert asked == [["A"], ["A", "B"]]
