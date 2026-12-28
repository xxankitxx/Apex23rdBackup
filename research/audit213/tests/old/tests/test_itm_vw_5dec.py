"""5 Dec 2026: the itm_vw shadow book (apex/engine/council/itm_vw.py): expiry days only, the in-the-money call, the
in-the-money put and the future on one side of their own VWAPs."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex import config  # noqa: E402
from apex.engine import conductor as cond, learning  # noqa: E402
from apex.engine.council import FIELDS, LiveDay, itm_vw  # noqa: E402
from tests.test_fade_14nov import _buys, _day  # noqa: E402


def _iday(day, exp, n=4000):
    """forward 25,010 all day: the ITM call is 24,900 CE, the ITM put 25,150 PE. Flat (every price at its VWAP) to
    row 1500, UP from 1500 to 2400, flat again, DOWN from 3300."""
    D = _day(day, exp, 0.0, n=n)
    D.K = np.append(D.K, [24900.0, 25150.0]); D.rr = np.append(D.rr, ["CE", "PE"])
    D.col[(24900, "CE")], D.col[(25150, "PE")] = 6, 7
    for j, dl in ((6, 0.70), (7, -0.70)):
        D.bid[:n, j], D.ask[:n, j], D.age[:n, j] = 180.0, 180.5, 0.5
        D.delta[:n, j], D.gamma[:n, j], D.theta[:n, j], D.iv[:n, j] = dl, 0.001, -0.05, 12.0
    D.fut[:n] = 25030.0; D.fvw[:n] = 25030.0
    D.avg[:n, 6] = D.avg[:n, 7] = 180.0
    D.ltp[:n, 6] = D.ltp[:n, 7] = 180.0
    D.ltp[1500:2400, 6], D.ltp[1500:2400, 7], D.fut[1500:2400] = 195.0, 165.0, 25045.0
    D.ltp[3300:n, 6], D.ltp[3300:n, 7], D.fut[3300:n] = 160.0, 200.0, 25000.0
    return D


def test_registered_as_a_shadow_book_in_no_pool():
    names = list(config.VARIANTS)
    assert config.VARIANTS["itm_vw"] == dict(config.VARIANTS["noise_brk"], council="itm_vw") and names[-1] == "noise_brk"
    assert "itm_vw" in learning.SHADOW_BOOKS and config.validate() == []
    assert "itm_vw" not in [m["book"] for m in cond.Conductor("2026-12-08", names, log_dir="").members]
    assert "itm_vw" not in cond.v4_books("2026-12-08")
    assert "avg" in FIELDS and LiveDay("2026-12-08", "2026-12-08").fvw.shape == LiveDay("2026-12-08", "2026-12-08").fwd.shape


def test_reading_needs_all_three_on_one_side():
    D = _iday("2026-11-17", "2026-11-17")
    assert itm_vw.reading(100, D) == 0 and itm_vw.reading(1600, D) == 1 and itm_vw.reading(3400, D) == -1
    D.fut[1600] = 25020.0                                    # the future under its VWAP: no longer UP
    assert itm_vw.reading(1600, D) == 0
    D.avg[1700, 7] = np.nan                                  # no VWAP for the ITM put: no reading
    assert itm_vw.reading(1700, D) is None
    D.fwd[1800] = 26010.0                                    # the ITM strikes are not on the chain: no reading
    assert itm_vw.reading(1800, D) is None


def test_buys_once_a_turn_on_expiry_day_only():
    s, out = _buys(_iday("2026-11-17", "2026-11-17"), itm_vw.Strategy, 3900)
    assert [a[1][2] for a in out] == ["CE", "PE"], out       # up at 1500: a call; down at 3300: a put; nothing in between
    assert all(i % 60 == 59 for i, _a in out) and 1500 <= out[0][0] < 1560 and 3300 <= out[1][0] < 3360
    assert "ITM VWAP up" in out[0][1][3] and "ITM VWAP down" in out[1][1][3]
    assert [x[1] for x in s.iv_log] == ["CE", "PE"]
    s, out = _buys(_iday("2026-11-16", "2026-11-17"), itm_vw.Strategy, 3900)      # the day before expiry: no entry
    assert out == [] and s.iv_log == []
