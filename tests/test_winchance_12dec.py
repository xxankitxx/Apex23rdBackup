"""12 Dec (docs/130): the held trade's counted win chance and the checked entry chips (apex/engine/winchance.py)."""
import json
import os
import sys

import numpy as np
import pytest

from apex.engine import winchance as WC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "research", "conductor"))


def _rows(n_days=14, per_day=8, seed=3):
    """trades whose early gain says how they end: a table fitted on them must learn that"""
    rng = np.random.default_rng(seed)
    out = []
    for d in range(n_days):
        for i in range(per_day):
            fam = WC.FAMS[(d + i) % 4]
            drift = rng.normal(0.0, 0.5)
            g = np.cumsum(rng.normal(drift, 1.0, 24))
            won = bool(g[-1] > 0)
            out.append(dict(day=f"2026-11-{d + 1:02d}", kind="live" if d >= 10 else "replay", fam=fam, t_in=1000.0 * i, rr="CE",
                            won=won, ret=float(g[-1]), g30=[round(float(v), 1) for v in g],
                            p10=40.0, p20=30.0, p30=20.0, p_stop=60.0,
                            t10=bool(i % 2 == 0), t20=bool(i % 4 == 0), t30=False, cstop=bool(i % 3 == 0)))
    return out


def test_family_names():
    assert WC.family("c20_9y") == WC.family("ts_c20_9y") == "ts_c20_9y"
    assert WC.family("ec_noise_brk") == "noise_brk"
    assert WC.family("fade3x") is None and WC.family(None) is None


def test_no_table_no_chance():
    assert WC.chance({}, "ts_c20_9y", 3.0, 120) is None
    assert WC.chance(None, "ts_c20_9y", 3.0, 120) is None
    assert WC.checked_chips({}, {"chips": [["a", 1], ["b", 2], ["c", 3]], "p": {"10": 40, "20": 30}, "p_stop_first": 50}) is None
    assert WC.load(os.path.join(ROOT, "no_such_dir", "win_chance.json")) == {}


def test_fit_learns_that_gain_and_time_matter():
    tbl = WC.fit(_rows())
    assert tbl["model"] and tbl["trades"] == 112 and tbl["days"] == 14
    up = WC.chance(tbl, "ts_c20_9y", 8.0, 600)
    flat = WC.chance(tbl, "ts_c20_9y", 0.0, 600)
    dn = WC.chance(tbl, "ts_c20_9y", -8.0, 600)
    assert 0.0 <= dn["p"] < flat["p"] < up["p"] <= 100.0
    assert WC.chance(tbl, "ts_c20_9y", 8.0, 1500)["p"] > WC.chance(tbl, "ts_c20_9y", 8.0, 60)["p"]      # the same gain later is worth more
    assert WC.chance(tbl, "fade3x", 8.0, 600) is None                                                # a book it never counted: no number
    assert up["book_n"] == 28 and up["trades"] == 112
    json.dumps(tbl)                                                                                   # the table is plain JSON


def test_proof_is_walk_forward_and_beats_the_flat_number():
    pr = WC.fit(_rows())["proof"]
    assert pr["warm_days"] == WC.WARM_DAYS and pr["readings"] == (14 - WC.WARM_DAYS) * 8 * 24
    assert pr["brier"] < pr["brier_flat"]
    assert sum(r["n"] for r in pr["table"]) == pr["readings"]
    assert set(pr["by_kind"]) == {"replay", "live"} and pr["trades"] == (14 - WC.WARM_DAYS) * 8


def test_too_few_trades_gives_no_model():
    tbl = WC.fit(_rows(n_days=2, per_day=4))
    assert tbl["model"] is None and WC.chance(tbl, "ts_c20_9y", 5.0, 300) is None


def test_checked_chips_move_towards_what_happened():
    tbl = WC.fit(_rows())
    sh = tbl["shift"]
    assert sh["p10"]["said"] == 40.0 and sh["p10"]["happened"] == 50.0 and sh["p10"]["d"] > 0          # card too low: raised
    assert sh["p_stop"]["d"] < 0                                                                       # card too high: lowered
    rc = {"chips": [["TOUCHES +10 %", 40], ["+20 % TARGET FIRST", 30], ["-10 % STOP FIRST", 60]], "p": {"10": 40.0, "20": 30.0, "30": 20.0},
          "p_stop_first": 60.0}
    ck = WC.checked_chips(tbl, rc)
    assert [c[0] for c in ck["chips"]] == [c[0] for c in rc["chips"]]
    assert ck["chips"][0][1] == 50 and ck["chips"][2][1] < 60 and ck["n"] == 112
    assert WC.checked_chips(tbl, None) is None and WC.checked_chips(tbl, {"chips": None}) is None


def test_conviction_carries_the_checked_chips_key():
    from apex.engine import trade_conviction as TC
    assert TC._checked(None) is None


def test_nightly_row_from_a_tape():
    import win_chance as N
    n = 4000
    opt = np.full((n, 3, 2, 2), np.nan, np.float32)
    opt[:, 1, 0, 0] = 100.0
    opt[1000:1200, 1, 0, 0] = np.linspace(100.0, 112.0, 200)        # entry at row 1000 at 100; +12 % 200 s later
    opt[1200:, 1, 0, 0] = 112.0
    D = {"K": np.array([24950.0, 25000.0, 25050.0]), "t_open": 1_000_000, "opt": opt}
    t = dict(key="NIFTY|OPT|2026-12-15|25000|CE", t_in=1_001_000.0, t_out=1_001_300.0, entry=100.0, rr="CE", ret_pct=11.5, exit=111.5,
             conviction={"p_10": 45.0, "p_20": 25.0, "p_30": 10.0, "probability_status": "first_passage_v3",
                         "reach": {"p_stop_first": 55.0, "stop_pct": 10, "minutes": 30}})
    r = N.trade_row(t, "c20_9y", "2026-12-11", "live", D, n)
    assert r["fam"] == "ts_c20_9y" and r["won"] and r["t10"] and not r["t20"] and not r["cstop"]
    assert len(r["g30"]) == 9 and r["g30"][0] == pytest.approx(1.8, abs=0.1) and r["g30"][-1] == 12.0
    assert r["p10"] == 45.0 and r["p_stop"] == 55.0
    rows = N.day_rows("2026-12-11", "live", {"ts_c20_9y": [t], "c20_9y": [dict(t)]}, D, n)
    assert len(rows) == 1                                           # the Leader and its exit twin share the entry: one row
    assert N.trade_row(dict(t, key="NIFTY|OPT|2026-12-15|26000|CE"), "c20_9y", "2026-12-11", "live", D, n) is None


def test_nightly_step_is_registered():
    sys.path.insert(0, os.path.join(ROOT, "research"))
    import nightly_all
    assert any(s[0] == "win_chance" and s[1] == "research/conductor/win_chance.py" for s in nightly_all.STEPS)
