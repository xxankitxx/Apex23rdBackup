"""13 Dec 2026: the open-interest money map (apex/engine/moneymap.py), a picture for the dashboard (docs/131)."""
import json
import math
import os
import types

import numpy as np

from apex.engine import moneymap as MM, indpanel as IP

CH = {"25900": {"call": 1000.0, "put": 9000.0}, "26000": {"call": 4000.0, "put": 6000.0},
      "26100": {"call": 8000.0, "put": 2000.0}, "26200": {"call": 5000.0, "put": 500.0}}
Q = {(25900, "CE"): 160.0, (25900, "PE"): 20.0, (26000, "CE"): 90.0, (26000, "PE"): 50.0,
     (26100, "CE"): 40.0, (26100, "PE"): 100.0}                     # 26200 has no quote on the feed


def test_pain_curve_by_hand():
    X, p = MM.pain_curve([100, 200], [10, 0], [0, 10], step=50)
    assert list(X) == [100, 150, 200] and list(p) == [1000, 1000, 1000]      # 10 puts 100 ITM | 500 + 500 | 10 calls 100 ITM
    X, p = MM.pain_curve([100, 200, 300], [5, 0, 0], [0, 0, 20], step=100)
    assert list(p) == [4000, 2500, 1000]


def test_book_step_average_cost():
    st = MM.book_step(None, 100, 10.0)
    assert st == [100.0, 10.0]
    st = MM.book_step(st, 300, 20.0)                                 # 200 new at 20: (100*10 + 200*20) / 300
    assert st[0] == 300 and abs(st[1] - 50.0 / 3) < 1e-9
    st = MM.book_step(st, 150, 99.0)                                 # a fall leaves at the average: the cost is unchanged
    assert st[0] == 150 and abs(st[1] - 50.0 / 3) < 1e-9
    assert MM.book_step(list(st), 500, float("nan")) == st           # no quote: the book waits
    assert MM.book_step(None, 10, float("nan")) is None


def test_minute_numbers_by_hand():
    mm = MM.Live("2026-12-11", "2026-12-15")
    v = mm.minute(0, 26040.0, CH, Q, 30.0)
    assert v["ok"] and v["n_strikes"] == 4 and v["n_quoted"] == 3 and v["t"] == "09:16"
    # in the money: calls 1000*140 + 4000*40 = 3.0 lakh ; puts 2000*60 + 500*160 = 2.0 lakh
    assert abs(v["call"]["itm_cr"] - 300000 / 1e7) < 1e-12 and abs(v["put"]["itm_cr"] - 200000 / 1e7) < 1e-12
    # premium worth on quoted strikes only: calls 1000*160 + 4000*90 + 8000*40
    assert abs(v["call"]["worth_cr"] - 840000 / 1e7) < 1e-12
    # rupees a point if the index settles higher: call OI below F (5000) minus put OI above F (2500), x 100
    assert abs(v["slope_cr_100"] - 2500 * 100 / 1e7) < 1e-12
    X, p = MM.pain_curve([25900, 26000, 26100, 26200], [1000, 4000, 8000, 5000], [9000, 6000, 2000, 500])
    assert v["maxpain"] == float(X[p.argmin()]) and abs(v["gap"] - (26040.0 - v["maxpain"])) < 1e-9
    assert v["cwall"] == {"k": 26100, "oi": 8000.0, "dist": 60.0} and v["pwall"] == {"k": 25900, "oi": 9000.0, "dist": 140.0}
    assert v["call"]["pnl_cr"] == 0 and v["under"] is None          # the first minute: bought and marked at one price
    assert [r["k"] for r in v["rows"]] == [26200, 26100, 26000, 25900]
    top = v["rows"][0]
    assert top["c"]["px"] != top["c"]["px"] and top["c"]["oi"] == 5000.0    # no quote: open interest only, nothing modelled
    json.dumps(IP._clean(v), allow_nan=False)                        # what the engine writes is valid JSON


def test_writers_go_under_water_when_premium_rises():
    mm = MM.Live("2026-12-11", "2026-12-15")
    mm.minute(0, 26040.0, CH, Q)
    q2 = dict(Q); q2[(26100, "CE")] = 70.0                           # the 26100 call from 40 to 70, same OI
    v = mm.minute(1, 26090.0, CH, q2)
    assert abs(v["call"]["pnl_cr"] - 8000 * (40.0 - 70.0) / 1e7) < 1e-12 and v["under"] == "call"
    r = next(r for r in v["rows"] if r["k"] == 26100)
    assert r["c"]["cost"] == 40.0 and r["c"]["be"] == 26140.0 and r["c"]["d_oi"] == 0.0
    ch3 = json.loads(json.dumps(CH)); ch3["26100"]["call"] = 16000.0  # 8000 more written at 70: average 55
    v = mm.minute(2, 26090.0, ch3, q2)
    r = next(r for r in v["rows"] if r["k"] == 26100)
    assert r["c"]["cost"] == 55.0 and r["c"]["d_oi"] == 8000.0 and v["f30"] == 50.0
    assert abs(v["call"]["near_oi_chg30"] - 100.0 * 8000 / 18000) < 1e-9


def test_book_is_saved_and_only_for_its_own_expiry(tmp_path):
    mm = MM.Live("2026-12-11", "2026-12-15")
    mm.minute(0, 26040.0, CH, Q)
    p = str(tmp_path / "money_map.json")
    IP.write_json(p, IP._clean(mm.saved()))
    book, since = MM.load_book(p, "2026-12-15")
    assert since == "2026-12-11" and book["26100|CE"] == [8000.0, 40.0] and "26200|CE" not in book
    assert MM.load_book(p, "2026-12-22") == ({}, None)
    assert MM.load_book(str(tmp_path / "none.json"), "2026-12-15") == ({}, None)
    nxt = MM.Live("2026-12-14", "2026-12-15", book, since)           # the next session carries the cost on
    v = nxt.minute(0, 26040.0, CH, {**Q, (26100, "CE"): 25.0})
    assert abs(v["call"]["pnl_cr"] - 8000 * 15.0 / 1e7) < 1e-12 and v["book_from"] == "2026-12-11"


def test_feed_open_interest_wins_over_a_stale_chain():
    mm = MM.Live("2026-12-11", "2026-12-15")
    v = mm.minute(0, 26040.0, CH, Q, 3400.0, {(26100, "CE"): 12000.0, (30000, "CE"): 5.0, (26000, "PE"): float("nan")})
    r = {x["k"]: x for x in v["rows"]}
    assert r[26100]["c"]["oi"] == 12000.0 and r[26000]["p"]["oi"] == 6000.0 and v["n_feed"] == 1 and v["chain_age"] == 3400.0
    L = types.SimpleNamespace(i=0, col={(26000, "CE"): 0, (26000, "PE"): 1}, oi=np.array([[5.0, 0.0]]))
    assert MM.oi_of(L) == {(26000, "CE"): 5.0} and MM.oi_of(types.SimpleNamespace(i=0, col={})) == {}


def test_no_chain_or_no_forward_gives_no_view():
    mm = MM.Live("2026-12-11", "2026-12-15")
    assert mm.minute(0, 26040.0, {}, Q)["ok"] is False
    assert mm.minute(0, float("nan"), CH, Q)["ok"] is False


def test_quotes_of_reads_one_second():
    L = types.SimpleNamespace(i=1, col={(26000, "CE"): 0, (26000, "PE"): 1},
                              bid=np.array([[1.0, 2.0], [10.0, 0.0]]), ask=np.array([[2.0, 3.0], [12.0, 5.0]]))
    assert MM.quotes_of(L) == {(26000, "CE"): 11.0}                   # a one-sided quote is no quote
    assert MM.quotes_of(L, 0) == {(26000, "CE"): 1.5, (26000, "PE"): 2.5}


def test_wired_as_a_picture_only():
    from apex import gateway, config
    assert gateway._LIVE_RE.match("money_map.json") and gateway._LIVE_RE.match("money_map_8790.json")
    root = config.ROOT
    rd = lambda *p: open(os.path.join(root, *p), encoding="utf-8").read()
    eng, js, html, css = rd("apex", "engine_main.py"), rd("apex", "static", "panels.js"), rd("apex", "static", "index.html"), rd("apex", "static", "style.css")
    assert "self._moneymap_feed(now_s, L, ip.live)" in eng and "def _moneymap_feed" in eng
    assert 'get("money_map"' in js and "renderMoney" in js and "not a signal" in js
    assert html.count('id="mmap"') == 1
    panel = html.split('id="mmap"', 1)[1].split("</section>", 1)[0]
    assert 'id="mmaphint"' in panel and 'id="mmapbody"' in panel and "display only" in panel
    assert ".mmap {" in css and html.index('id="fold-money"') < html.index('id="mmap"')      # 25 Dec: in a closed fold
    # nothing that decides a trade reads the module: only the engine's display feed and the preview import it
    users = []
    for d, _, fs in os.walk(os.path.join(root, "apex")):
        if "tradecard" in d:                 # the trade card's desks name the money map in their notes; they read a view
            continue
        for f in fs:
            if f.endswith(".py") and f != "moneymap.py" and "moneymap" in open(os.path.join(d, f), encoding="utf-8").read():
                users.append(f)
    assert sorted(users) == ["engine_main.py", "preview_server.py"]
