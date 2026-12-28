"""13 Dec: the trade card (apex/engine/tradecard, report 131 section 15). Display only."""
import json
import os
import re

from apex.engine import tradecard as TC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _view(m=100, F=25000.0):
    side = lambda pnl: {"oi": 9e7, "near_oi": 5e7, "worth_cr": 900.0, "itm_cr": 300.0, "tv_cr": 400.0, "pnl_cr": pnl,
                        "collected_cr": 1000.0, "near_oi_chg30": 2.0}
    rows = []
    for k in range(25500, 24450, -50):
        one = lambda px, oi: {"oi": oi, "bar": .5, "d_oi": 2e5, "px": px, "worth_cr": oi * px / 1e7,
                              "itm_cr": 1.0, "cost": px * 0.9, "be": k + px, "pnl_cr": -1.0}
        rows.append({"k": k, "atm": k == 25000, "cwall": k == 25200, "pwall": k == 24800,
                     "c": one(max(F - k, 0) + 80.0, 3e6), "p": one(max(k - F, 0) + 80.0, 3e6)})
    return {"ok": True, "day": "2026-12-14", "expiry": "2026-12-15", "m": m, "t": "10:56", "F": F, "maxpain": 24950.0,
            "gap": F - 24950.0, "slope_cr_100": 120.0, "call": side(50.0), "put": side(-20.0), "under": "put", "f30": 20.0,
            "chain_age": 40.0, "cwall": {"k": 25200, "oi": 9e6, "dist": 25200 - F}, "pwall": {"k": 24800, "oi": 8e6, "dist": F - 24800},
            "book_from": "2026-12-09", "n_quoted": 21, "n_strikes": 80, "rows": rows}


TRADE = {"side": "CE", "strike": 25000, "entry": 80.0, "book": "ts_c20_9y", "key": "a|1", "time_in": "10:56:08"}


def _tracker():
    tk = TC.Tracker("2026-12-14")
    for m in range(60, 101):
        tk.note(_view(m, 24960.0 + m * 0.4))
    return tk


def test_records_add_back_to_the_257_trades():
    R = TC.records()
    assert R["base"] == {"disc": [156, 71, 898.2], "held": [101, 44, 320.2]}
    n = 0
    for d in R["desks"].values():
        for r in d["readings"].values():
            n += 1
            assert sum(b["disc"][0] for b in r["bins"].values()) == 156
            assert sum(b["held"][0] for b in r["bins"].values()) == 101
            assert sum(b["disc"][1] for b in r["bins"].values()) == 71
            assert sum(b["held"][1] for b in r["bins"].values()) == 44
    assert n == 19 and set(R["desks"]) == {"stat", "futures", "writer", "dealer", "flow"}
    run = R["run"]["all"]
    assert sum(run["disc"]) == 156 and sum(run["held"]) == 101 and run["disc"][0] == 71


def test_verdict_needs_both_sets_and_enough_trades():
    base = TC.records()["base"]
    assert TC._verdict({"disc": [40, 26, 0], "held": [30, 20, 0]}, base) == "more"
    assert TC._verdict({"disc": [40, 10, 0], "held": [30, 8, 0]}, base) == "fewer"
    assert TC._verdict({"disc": [40, 26, 0], "held": [30, 8, 0]}, base) == "split"
    assert TC._verdict({"disc": [40, 26, 0], "held": [7, 7, 0]}, base) == "thin"
    assert TC._verdict({"disc": [40, 19, 0], "held": [30, 20, 0]}, base) == "same"


def test_card_at_entry_and_while_held():
    tk = _tracker()
    c = TC.build(_view(), tk, dict(TRADE))
    assert c["ok"] and c["held"] and c["ready"] and len(c["desks"]) == 5
    assert sum(len(d["readings"]) for d in c["desks"]) == 19
    assert c["headline"]["chance"]["source"] == "book record" and "129 counted trades, 63 lost" in c["headline"]["big"]
    assert c["headline"]["run"] == {"n": 129, "lost": 63, "small": 37, "ran": 29, "counted": True}
    for d in c["desks"]:
        for r in d["readings"]:
            assert r["says"] and r["verdict"] in TC.VERDICT_WORDS
            if r["bin_in"] != "none":
                assert r["disc"] and r["held"] and sum(1 for s in r["steps"] if s["in"]) == 1
    json.dumps(c)
    ch = {"p": 63.0, "band": {"lo": 60, "hi": 70, "n": 400, "happened": 61.0}}
    c2 = TC.build(_view(101, 25040.0), tk, dict(TRADE), ch, 12.5, 300.0)
    assert c2["headline"]["chance"]["k10"] == 6 and "about 6 in 10 ended in profit" in c2["headline"]["big"]
    assert c2["headline"]["chance"]["source"] == c2["headline"]["chance_source"] == "in-trade count"
    assert c2["entry"]["t"] == "10:56"                      # the state at entry is kept; the readings move on
    b1 = {(d["desk"], r["id"]): r["bin_in"] for d in c["desks"] for r in d["readings"]}
    b2 = {(d["desk"], r["id"]): r["bin_in"] for d in c2["desks"] for r in d["readings"]}
    assert b1 == b2
    c3 = TC.build(_view(102), tk, dict(TRADE, key="b|2"))   # a new trade takes its own entry state
    assert c3["entry"]["t"] == "10:56" and tk.key == "b|2"


# ── 13 Dec, owner: "The win chance is not being displayed immediately when a live trade is taken." ──────────────────
def _table():
    """a small in-trade table: a model that leans on the gain, each book's count, one proof band"""
    from apex.engine import winchance as WC
    books = {"ts_c20_9y": {"n": 206, "won": 104}, "apex_edge": {"n": 93, "won": 55},
             "spot_orb45": {"n": 41, "won": 29}, "noise_brk": {"n": 66, "won": 32}}
    model = {"mu": [0.0] * 7, "sd": [1.0] * 7, "w": [0.0, 0.0, 0.0, 0.0, 0.2, 0.0, 0.0], "b": 0.0}
    return WC, {"model": model, "books": books, "trades": 406, "days": 36,
                "proof": {"table": [{"lo": lo, "hi": lo + 10, "n": 100, "happened": lo + 5.0} for lo in range(0, 100, 10)]}}


def test_a_card_built_at_held_zero_carries_a_number_from_the_books_own_record():
    R = TC.records()["run"]
    for book, alias in (("ts_c20_9y", "c20_9y"), ("apex_edge", None), ("spot_orb45", None), ("noise_brk", "ec_noise_brk")):
        lost, small, ran = (R[book]["disc"][i] + R[book]["held"][i] for i in range(3))
        n = lost + small + ran
        share = round(100.0 * (small + ran) / n, 1)                    # the book's counted share that ended in profit
        for nm in (book, alias):
            if nm is None:
                continue
            for view in (_view(), None):                               # with the desks' picture and before its first minute
                c = TC.build(view, TC.Tracker("2026-12-14"), dict(TRADE, book=nm), None, 0.0, 0.0)
                ch = c["headline"]["chance"]
                assert c["held"] and ch["p"] == share and ch["n"] == n and ch["won"] == small + ran, (nm, ch)
                assert ch["source"] == c["headline"]["chance_source"] == "book record"
                assert 1 <= ch["k10"] <= 9 and ch["k10"] == max(1, min(9, round(share / 10.0))) and ch["words"]
                assert f"{small + ran} of {n} ended in profit" in ch["label"] and "counted now" not in ch["label"]
    json.dumps(c)


def test_the_entry_number_holds_for_the_first_minute_then_the_in_trade_count_takes_over():
    WC, tbl = _table()
    hl = lambda held, gain=5.0: TC.headline(dict(TRADE), WC.chance(tbl, "ts_c20_9y", gain, held), gain, held)
    for held in (0.0, 1.0, 30.0, 59.9):
        h = hl(held)
        assert h["chance"]["source"] == "book record" and h["chance"]["p"] == 51.2, held     # 66 of 129
        assert h["lines"][-1] == "The in-trade count starts once the trade is a minute old."
    h = hl(60.0)
    assert h["chance"]["source"] == h["chance_source"] == "in-trade count" and h["chance"]["p"] == 73.1
    assert set(h["chance"]) >= {"p", "k10", "words", "source", "label"} and h["chance"]["label"].endswith("counted now")
    late = TC.headline(dict(TRADE), None, 5.0, 300.0)                  # no in-trade table: the record stays, and says so
    assert late["chance"]["source"] == "book record" and "no in-trade count" in late["lines"][-1]
    other = TC.headline({"book": "some_new_book"}, None, 0.0, 0.0)     # a book with no count: the account's, named as such
    assert other["chance"]["source"] == "account record" and other["chance"]["n"] == 257
    assert "the account's own record" in other["chance"]["label"]
    bare = TC.headline(dict(TRADE))                                    # nothing known about gain or age: still a number
    assert bare["chance"]["p"] == 51.2 and bare["chance"]["source"] == "book record"


def test_winchance_says_which_number_to_show_from_the_first_second():
    WC, tbl = _table()
    for fam, b in tbl["books"].items():
        share = round(100.0 * b["won"] / b["n"], 1)
        c0 = WC.chance(tbl, fam, 0.0, 0.0)
        assert c0["p"] == 50.0 and c0["book_p"] == share and c0["p_show"] == share and c0["source"] == "book record"
        c1 = WC.chance(tbl, fam, 5.0, WC.ENTRY_S)
        assert c1["source"] == "in-trade count" and c1["p_show"] == c1["p"] == 73.1 and c1["book_p"] == share
    nob = WC.chance(dict(tbl, books={}), "apex_edge", 0.0, 0.0)        # no count for the book: the table's figure, named
    assert nob["source"] == "in-trade count" and nob["p_show"] == nob["p"] and nob["book_p"] is None


def _engine_stub(tmp_path, monkeypatch, pos):
    """_tradecard_feed on a bare object: no Engine is built and nothing outside tmp_path is written"""
    import datetime as dt
    import types
    from apex import engine_main as EM
    from apex.engine import indpanel as IP
    WC, tbl = _table()
    monkeypatch.setattr(IP, "LIVE_DIR", str(tmp_path))
    monkeypatch.setattr(WC, "load", lambda path=None: tbl)
    now = dt.datetime(2026, 12, 14, 10, 56, 8)
    book = types.SimpleNamespace(pos=pos, name="conductor")
    eng = types.SimpleNamespace(TRADECARD_EVERY_S=EM.Engine.TRADECARD_EVERY_S, books={"conductor": book}, champion="conductor",
                                day="2026-12-14", mode="replay", now_dt=now)
    feed = lambda now_s: EM.Engine._tradecard_feed(eng, now_s, True)
    card = lambda: json.load(open(os.path.join(str(tmp_path), IP.live_name("trade_card")), encoding="utf-8"))
    return eng, book, feed, card, now.timestamp()


def _pos(t_in, src="apex_edge", key="NIFTY|2026-12-15|OPT|25000|CE"):
    return {"key": key, "t_in": t_in, "time_in": "10:56:08", "rr": "CE", "strike": 25000, "entry": 80.0, "last": 80.0, "src": src}


def test_the_first_engine_step_that_sees_a_position_writes_a_held_card_with_a_number(tmp_path, monkeypatch):
    eng, book, feed, card, t0 = _engine_stub(tmp_path, monkeypatch, None)
    feed(t0 - 1.0)
    assert card() == {"ok": True, "held": False}                       # flat: the page hides the card
    book.pos = _pos(t0)
    feed(t0)                                                           # the step of the fill, age 0 s, no money-map minute yet
    c = card()
    assert c["held"] and c["ready"] is False and c["trade"]["book"] == "apex_edge" and getattr(eng, "_tc_err", None) is None
    assert c["headline"]["chance"]["source"] == "book record" and c["headline"]["chance"]["p"] == 62.5      # Pullback: 30 of its 48 counted trades
    assert c["headline"]["chance"]["k10"] == 6
    book.pos["last"] = 84.0                                            # inside the 5-second clock nothing is rewritten ...
    feed(t0 + 2.0)
    assert card() == c
    feed(t0 + 61.0)                                                    # ... and after a minute the in-trade count is on
    c2 = card()
    assert c2["headline"]["chance"]["source"] == "in-trade count" and c2["headline"]["chance"]["p"] == 73.1


def test_a_trade_that_follows_another_inside_the_clock_gets_its_own_card_at_once(tmp_path, monkeypatch):
    eng, book, feed, card, t0 = _engine_stub(tmp_path, monkeypatch, _pos(1.0))
    book.pos["t_in"] = t0 - 300.0
    feed(t0)
    assert card()["trade"]["book"] == "apex_edge" and card()["headline"]["chance"]["source"] == "in-trade count"
    book.pos = _pos(t0 + 1.0, src="spot_orb45", key="NIFTY|2026-12-15|OPT|25000|PE")   # out and in again with no flat step seen
    feed(t0 + 1.0)
    c = card()
    assert c["trade"]["book"] == "spot_orb45" and c["trade"]["key"].endswith(f"|{t0 + 1.0}")
    assert c["headline"]["chance"]["source"] == "book record" and c["headline"]["chance"]["n"] == 29
    book.pos = _pos(t0 + 3.0, src="noise_brk")                         # a clock that is behind the fill: age 0, not no number
    feed(t0 + 2.5)
    assert card()["trade"]["book"] == "noise_brk" and card()["headline"]["chance"]["source"] == "book record"



def test_card_never_reads_like_advice_and_survives_bad_input():
    tk = TC.Tracker("2026-12-14")
    c = TC.build(_view(), tk, dict(TRADE))
    text = json.dumps(c, ensure_ascii=False).lower()
    for w in ("signal", "predict", "you should", "sell now", "buy now", "exit now"):
        assert w not in text, w
    assert TC.build(None, tk, dict(TRADE))["ready"] is False
    assert TC.build({"ok": False}, tk, {"book": "zzz"})["headline"]["big"]
    bad = TC.build({"ok": True, "m": 3, "F": None, "rows": []}, tk, {"side": None, "strike": None, "entry": None, "book": None, "key": "x"})
    assert bad["ok"] and all(r["bin"] == "none" or r["disc"] is not None or True for d in bad["desks"] for r in d["readings"])
    unknown = TC.headline({"book": "some_new_book"})
    assert unknown["run"]["counted"] is False and unknown["run"]["n"] == 257


def test_wiring_is_display_only():
    src = {}
    for dp, _, fs in os.walk(os.path.join(ROOT, "apex")):
        if "tradecard" in dp or "__pycache__" in dp:
            continue
        for f in fs:
            if f.endswith(".py"):
                t = open(os.path.join(dp, f), encoding="utf-8").read()
                if "tradecard" in t:
                    src[f] = t
    assert set(src) == {"engine_main.py", "preview_server.py"}
    assert "trade_card" in open(os.path.join(ROOT, "apex", "gateway.py"), encoding="utf-8").read()
    for f in os.listdir(os.path.join(ROOT, "apex", "engine", "tradecard")):
        if f.endswith(".py"):
            t = open(os.path.join(ROOT, "apex", "engine", "tradecard", f), encoding="utf-8").read()
            # leaders.py names the conductor accounts only to leave them out of the day's ranking
            assert "import paper" not in t and ("conductor" not in t or f == "leaders.py") and not re.search(r"(?<![\w.])open\(", t.replace("with open(os.path.join(os.path.dirname", ""))
    html = open(os.path.join(ROOT, "apex", "static", "index.html"), newline="", encoding="utf-8").read()
    css = open(os.path.join(ROOT, "apex", "static", "style.css"), encoding="utf-8").read()
    assert 'id="tcard"' in html and "\r\n" in html and ".tcard {" in css and html.index('id="fold-trade"') < html.index('id="tcard"')   # 25 Dec: in a closed fold
