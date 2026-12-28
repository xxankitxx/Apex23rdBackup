"""2 Dec 2026: the noise_brk shadow book (apex/engine/council/noise_brk.py) and its band file."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex import config  # noqa: E402
from apex.engine import conductor as cond, learning  # noqa: E402
from apex.engine.council import noise_brk  # noqa: E402
from tests.test_fade_14nov import _buys, _buys_skipping, _day  # noqa: E402


def _band(tmp_path, day="2026-11-16", w=0.002, pc=25010.0, n_days=14, key="days"):
    b = {"prof": [w] * 375, "pc": pc, "n_days": n_days}
    J = {"version": 1, "days": {day: b} if key == "days" else {}, "next": dict(b, asof=day) if key == "next" else None}
    p = tmp_path / f"band_{key}_{day}_{n_days}.json"
    p.write_text(json.dumps(J), encoding="utf-8")
    return str(p)


def _nday(day, exp, path, n=4000):
    """25,010 flat, 25,100 from row 1500 to 2400 (above a 0.2 % band: 25,060), back to 25,010, then 24,900 from 3300."""
    D = _day(day, exp, 0.0, n=n)
    f = np.full(n, 25010.0)
    f[1500:2400] = 25100.0
    f[3300:] = 24900.0
    D.fwd[:n] = f
    return D


def _cls(path):
    class S(noise_brk.Strategy):
        BAND = path
    return S


def test_registered_last_and_in_the_account_from_3_dec(monkeypatch):
    """2 Dec evening (owner: "Yes, add it"): shadow on 2 Dec, the account's fourth and last book from 3 Dec."""
    monkeypatch.setattr(cond, "VETO_OFF", None)
    monkeypatch.setattr(cond, "REGIME_V4_FROM", "2026-12-02")
    monkeypatch.setattr(cond, "REGIME_NOISE_FROM", "2026-12-03")
    names = list(config.VARIANTS)
    assert names[-1] == "noise_brk" and config.VARIANTS["noise_brk"].get("twin") and config.validate() == []
    assert "noise_brk" in learning.SHADOW_BOOKS and config.REGIME_NOISE_FROM == "2026-12-03"
    assert not cond.pool_problems(cond.load_pool())
    assert "noise_brk" not in [m["book"] for m in cond.Conductor("2026-12-02", names).members]
    assert [m["book"] for m in cond.Conductor("2026-12-03", names).members] == ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
    assert cond.v4_books("2026-12-02") == cond.REGIME_V4_BOOKS and cond.v4_books("2026-12-03")[-1] == "noise_brk"
    t = {"expiry": "2026-12-08", "rr": "PE"}
    assert cond.regime_admit("2026-12-02", {"book": "noise_brk"}, t) is not None
    assert cond.regime_admit("2026-12-03", {"book": "noise_brk"}, t) is None
    # the leader's same-side rule is the leader's: after the book's own losing put, its next put is still admitted
    lost = [{"src": "noise_brk", "t_out": 1000.0, "pnl_rs": -500.0, "rr": "PE", "spot_in": 26000.0}]
    assert cond.regime_admit("2026-12-03", {"book": "noise_brk"}, dict(t, spot_in=25900.0), closed=lost, now_s=2000.0) is None
    monkeypatch.setattr(cond, "REGIME_NOISE_FROM", "9999-12-31")          # the switch
    assert cond.regime_admit("2026-12-03", {"book": "noise_brk"}, t) is not None


def test_buys_with_the_break_once_a_side_until_price_is_back_inside(tmp_path):
    p = _band(tmp_path)
    s, out = _buys(_nday("2026-11-16", "2026-11-17", p), _cls(p), 3900)
    assert [a[1][2] for a in out] == ["CE", "PE"], out                    # up break: a call; later down break: a put
    assert all(i % 60 == 59 for i, _a in out) and 1500 <= out[0][0] < 1560 + 60 and out[1][0] >= 3300
    assert "NOISE BREAK up" in out[0][1][3] and "NOISE BREAK down" in out[1][1][3]
    assert [x[1] for x in s.nb_log] == ["CE", "PE"]                       # one signal a side: no second call while outside
    # the band is max(open, yesterday's close) up and min(...) down: a far higher yesterday's close moves the top away
    p2 = _band(tmp_path, pc=25200.0, n_days=15)
    s, out = _buys(_nday("2026-11-16", "2026-11-17", p2), _cls(p2), 3900)
    assert [a[1][2] for a in out] == ["PE"]
    # a missed second 59 is read once, late
    s, base = _buys(_nday("2026-11-16", "2026-11-17", p), _cls(p), 2000)
    s, late = _buys_skipping(_nday("2026-11-16", "2026-11-17", p), _cls(p), 2000, base[0][0])
    assert len(late) == 1 and late[0][0] == base[0][0] + 1 and late[0][1][2] == "CE"


def test_no_entry_on_expiry_day_or_without_a_good_band(tmp_path):
    p = _band(tmp_path)
    s, out = _buys(_nday("2026-11-17", "2026-11-17", p), _cls(p), 3900)
    assert out == [] and s.nb_dte == 0
    s, out = _buys(_nday("2026-11-16", "2026-11-17", p), _cls(str(tmp_path / "none.json")), 3900)
    assert out == [] and s.nb_why == "no band file"
    short = _band(tmp_path, n_days=9)
    s, out = _buys(_nday("2026-11-16", "2026-11-17", short), _cls(short), 3900)
    assert out == [] and s.nb_why == "band incomplete"


def test_the_next_band_serves_only_a_later_day_and_only_while_fresh(tmp_path):
    p = _band(tmp_path, day="2026-11-13", key="next")
    assert noise_brk.band_for("2026-11-16", p)[0] is not None            # the session after a weekend
    assert noise_brk.band_for("2026-11-13", p) == (None, "no band for this day")     # never its own day
    assert noise_brk.band_for("2026-11-12", p)[0] is None
    b, why = noise_brk.band_for("2026-11-30", p)
    assert b is None and "days old" in why
    bad = tmp_path / "bad.json"; bad.write_text("{not json", encoding="utf-8")
    assert noise_brk.band_for("2026-11-16", str(bad)) == (None, "no band file")


def test_the_nightly_builder_reads_only_earlier_sessions(tmp_path):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "conductor"))
    import noise_band
    mc = {f"2026-10-{k + 1:02d}": (100.0, np.full(375, 100.0 + (k % 3))) for k in range(16)}
    out = str(tmp_path / "nb.json")
    rec = noise_band.build(out, mc=mc)
    days = sorted(mc)
    assert rec["next"]["asof"] == days[-1] and rec["next"]["frm"] == days[-14] and rec["next"]["n_days"] == 14
    assert abs(rec["next"]["prof"][10] - np.mean([abs((100.0 + (k % 3)) / 100.0 - 1) for k in range(2, 16)])) < 1e-6
    assert noise_brk.band_for("2026-10-19", out)[0]["pc"] == 100.0 + (15 % 3)
