"""10 Dec 2026: the agreement panel (apex/engine/agree.py) and the 4-point bar of the premium-held-up panel."""
import types

from apex.engine import agree as AG, revisit as RV


def _b(pos=None, trades=()):
    return types.SimpleNamespace(pos=pos, trades=list(trades))


def test_view_and_buckets():
    assert AG.view_of({"rr": "CE"}, [], 100.0) == ("CE", "holding")
    assert AG.view_of(None, [{"t_in": 0.0, "rr": "PE"}], AG.RECENT_S - 1)[0] == "PE"
    assert AG.view_of(None, [{"t_in": 0.0, "rr": "PE"}], AG.RECENT_S + 1) == (None, None)
    assert [AG.bucket(a, d) for a, d in ((0, 0), (3, 5), (5, 3), (20, 2), (40, 5), (60, 3))] == ["against", "against", "few", "some", "many", "most"]
    assert not AG.is_voice("conductor_f3") and not AG.is_voice("random_entry") and AG.is_voice("c20_9x")


def test_chance_is_a_count_pulled_to_the_average():
    tbl = {"base": [100, 50], "h": {"0": {"most": [20, 16]}, "300": {"most": [10, 9]}}}
    c = AG.chance(tbl, 50, 2, 10.0)
    assert (c["n"], c["won"], c["lost"], c["after_s"]) == (20, 16, 4, 0) and c["p"] == round(100 * (16 + 10) / 40, 1)
    assert AG.chance(tbl, 50, 2, 400.0)["after_s"] == 300
    assert AG.chance(tbl, 1, 9, 0.0)["n"] == 0 and AG.chance(tbl, 1, 9, 0.0)["p"] == 50.0      # no cases: the plain average
    assert AG.chance(None, 1, 1, 0.0) is None


def test_live_lists_every_book_once_and_follows_the_change():
    tbl = {"base": [100, 50], "h": {"0": {"few": [30, 18], "against": [30, 9]}}}
    acct = _b(pos={"key": "K", "t_in": 1000.0, "rr": "CE", "strike": 26000, "time_in": "10:00:00", "entry": 100.0, "src": "ts_c20_9y"})
    books = {"conductor": acct, "ts_c20_9y": _b(pos={"rr": "CE"}), "conductor_f1": _b(pos={"rr": "PE"}),
             "a": _b(pos={"rr": "CE", "strike": 26000, "time_in": "09:59:00"}), "b": _b(), "c": _b(), "spot_orb45": _b()}
    lv = AG.Live("2026-12-10", tbl, ("ts_c20_9y", "spot_orb45"))
    v = lv.step(books, "conductor", 1005.0, "10:00:05")
    assert v["trade"]["book"] == "ts_c20_9y" and v["trade"]["acct_book"]
    assert [x["book"] for x in v["agree"]] == ["a"] and v["disagree"] == [] and v["silent"] == ["b", "c", "spot_orb45"]
    assert v["chance"]["group"] == AG.LABEL["few"] and len(v["path"]) == 1
    assert lv.step(books, "conductor", 1006.0, "10:00:06") is None                      # nothing changed: nothing written
    books["b"].pos = {"rr": "PE", "strike": 26000, "time_in": "10:00:07"}
    books["c"].pos = {"rr": "PE", "strike": 26000, "time_in": "10:00:07"}
    v = lv.step(books, "conductor", 1008.0, "10:00:08")
    assert len(v["disagree"]) == 2 and v["chance"]["group"] == AG.LABEL["against"] and len(v["path"]) == 2
    assert v["chance"]["p"] < v["first"]["p"]
    acct.trades.append(dict(acct.pos, t_out=1100.0, time_out="10:01:40", ret_pct=-3.0, reason="x")); acct.pos = None
    v = lv.step(books, "conductor", 1101.0, "10:01:41")
    assert v["trade"]["open"] is False and v["first"]["a"] == 1 and v["last"]["d"] == 2


def test_premium_panel_takes_only_four_points_dearer():
    lv = RV.Live("2026-12-10", "2026-12-15")
    f = dict(held=True, side="CE", mode="away", strike=26000.0, s=26000.0, p0=90.0, m0=3, p1=93.0, extra=3.5, raw=3.0, fair=89.5,
             basis=1.0, vol=2.5, decay=-0.5, other=None, beats=1, refs=1, kind="alone", exc=-15.0, gap=7, spread=0.2)
    lv._track(10, [f])
    assert lv.events == []                                                              # 3 points dearer: not shown, no sound
    lv._track(11, [dict(f, raw=RV.MIN_DEARER, p1=94.0, extra=4.5)])
    assert len(lv.events) == 1 and lv.view(11)["rule"]["min_dearer"] == 4.0


def test_gateway_serves_every_live_panel_file():
    """11 Dec: the who-agrees panel was empty on the live page because the gateway's list of live files did not have
    its name (the preview server has its own list, so the preview showed it). Every file panels.js asks for must be
    served by the gateway, on the live port and on any other."""
    import os, re
    from apex import gateway
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    js = open(os.path.join(root, "apex", "static", "panels.js"), encoding="utf-8").read()
    names = re.findall(r'\bget\("([a-z_]+)"', js)
    assert "agree" in names and len(names) >= 4, names
    for n in names:
        assert gateway._LIVE_RE.match(n + ".json") and gateway._LIVE_RE.match(n + "_8790.json"), n
    html = open(os.path.join(root, "apex", "static", "index.html"), encoding="utf-8").read()
    # 25 Dec (owner: nothing appears or vanishes): the panel keeps its place inside a fold and says "NO TRADE" when flat
    assert '<section class="agree" id="agree"' in html and '<section class="agree" id="agree" hidden' not in html
    assert "sec.hidden = " not in js.split("function renderAgree(", 1)[1].split("function renderMoney(", 1)[0]


def test_trade_card_names_the_book():
    """12 Dec (owner: "the live panel still didn't show which book took the trade"): the trade card itself prints the
    book, from the position's own "src" (the account's position carries it; the publish does not drop it)."""
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    js = open(os.path.join(root, "apex", "static", "app.js"), encoding="utf-8").read()
    assert 'const srcBook = p.src ||' in js and 'Trade given by <b>' in js and "${srcLine}" in js
    eng = open(os.path.join(root, "apex", "engine_main.py"), encoding="utf-8").read()
    assert 'pos.pop("src"' not in eng
    con = open(os.path.join(root, "apex", "engine", "conductor.py"), encoding="utf-8").read()
    assert '"src": own["book"]' in con
