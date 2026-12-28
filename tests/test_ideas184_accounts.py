"""docs/183 C-02 / docs/184: account cash and the main display must tell ONE story.

The engine side: account-basis aggregates published BESIDE the legacy ones, the pricing method of each leg in the
publisher and the exit log, the recorded quote age on the published closed row. Constructed quotes only; the fixture
charges are the repository's illustrative ones (apex/engine/summit_entry.fees), not an exchange contract note.

The worked example is docs/183's own: 975 units, rule (source) price 97 -> 103 = +5,850.00; the account buys
650 @ 100 + 325 @ 100.50 and sells 650 @ 99 + 325 @ 98.50, pays 67.59 + 208.66, and ends 1,576.25 poorer at 98,423.75.
"""
import copy
import inspect
import json
import re

import pytest

from apex import config, engine_main
from apex.engine import conductor, paper, summit, truefill

from tests.test_truefill_23dec import BEFORE, DAY, KEY, _account, _market

LEGACY = ("entry", "exit", "pnl_pts", "pnl_rs", "ret_pct", "qty", "lots", "reason", "capital_after")
LEGACY_STATS = ("name", "trades", "wins", "pnl_pts", "pnl_rs", "capital", "win_rate", "open")


def _round_trip(asks=None, bids=None, exit_px=103., quote=True, day=DAY, capital=100000., book=None, policy=None,
                spoil_buy=None):
    """One account trade on the constructed market. Returns (book, policy, held position copy, closed trade)."""
    kw = {}
    if asks is not None:
        kw["asks"] = asks
    if bids is not None:
        kw["bids"] = bids
    ctx, q, pos = _market(day, **kw)
    if policy is None:
        policy, book = _account(day, capital)
    if spoil_buy == "no quote":
        ctx["by_key"] = {}
    held = policy._open(book, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    held = copy.deepcopy(held)
    ctx["by_key"] = {KEY: q}
    ctx["now_s"] = 160.
    q.update(ltp=exit_px)
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    t = paper.close_trade(book, ctx, exit_px, "TEST exit", q if quote else None)
    return book, policy, held, t


# ── the worked example ─────────────────────────────────────────────────────────────────────────────────────────────
def test_worked_example_is_one_account_loss_and_the_rule_reference_still_reconciles():
    cb, _, held, t = _round_trip()
    # docs/183's arithmetic, reproduced by the code and not typed in
    assert held["qty"] == 975 and held["lots"] == 15
    assert held["fill_entry"] * 975 == pytest.approx(97662.50) and t["fill_exit"] * 975 == pytest.approx(96362.50)
    assert held["buy_fee"] == pytest.approx(67.59, abs=.005) and t["fees_rs"] == pytest.approx(276.25, abs=.005)
    assert t["net_rs"] == pytest.approx(-1576.25, abs=.005) and cb.capital == pytest.approx(98423.75, abs=.005)
    # the legacy fields: the rule (source) reference, before charges, exactly as before
    assert (t["entry"], t["exit"], t["pnl_pts"], t["pnl_rs"]) == (97., 103., 6., 5850.)
    row = cb.stats()
    # legacy stats row: unchanged meaning and values (a WIN of +5,850 on source points) ...
    assert {k: row[k] for k in LEGACY_STATS} == dict(name="trial_summit", trades=1, wins=1, pnl_pts=6., pnl_rs=5850.,
                                                     capital=98424., win_rate=100., open=False)
    # ... and BESIDE it the account's own truth: ONE LOSS of 1,576.25
    a = row["acct"]
    assert (a["trades"], a["wins"], a["losses"], a["flat"]) == (1, 0, 1, 0)
    assert a["net_rs"] == pytest.approx(-1576.25, abs=.005) and a["ref_rs"] == 5850.
    assert a["fees_rs"] == pytest.approx(276.25, abs=.005)
    assert a["legs"] == {"sweep": 2, "touch": 0, "ltp": 0} and a["estimated"] is False and a["unpriced"] == 0
    # opening cash + net closes + identified adjustments = closing cash
    assert a["open_rs"] == 100000. and a["close_rs"] == pytest.approx(98423.75, abs=.005)
    assert a["day_rs"] == pytest.approx(-1576.25, abs=.005)
    assert a["open_rs"] + a["net_rs"] + a["adj_rs"] + a["legacy_rs"] == pytest.approx(a["close_rs"], abs=.005)
    assert a["residual_rs"] == 0. and a["reconciled"] is True
    json.dumps(row, allow_nan=False)                                    # the row goes on the wire as it is


def test_no_order_rule_input_or_size_changes_as_a_side_effect():
    """The same trade before and after the aggregate is read: every legacy field and the capital are identical, and
    asking for the aggregate does not write to the trade (its revision counter does not move)."""
    cb, _, held, t = _round_trip()
    before = {k: t[k] for k in LEGACY}
    rev, cap = t._rev, cb.capital
    for _ in range(3):
        cb.stats()
        paper.fill_basis(t)
    assert {k: t[k] for k in LEGACY} == before and t._rev == rev and cb.capital == cap
    assert before == dict(entry=97., exit=103., pnl_pts=6., pnl_rs=5850., ret_pct=t["ret_pct"], qty=975, lots=15,
                          reason="TEST exit", capital_after=cb.capital)
    assert t["ret_pct"] == pytest.approx(6.186, abs=.001)
    # the size of the NEXT order comes from the capital, which moved by net_rs only
    assert cb.capital == pytest.approx(config.START_CAPITAL + t["net_rs"])


def test_source_books_and_older_sessions_publish_exactly_the_legacy_row():
    """No true-fill trade -> no `acct` key: the row a non-account book or an earlier session publishes is unchanged."""
    cb, _, held, t = _round_trip(day=BEFORE)
    assert "true_fill" not in t and t["pnl_rs"] == round(6. * held["qty"], 2)
    row = cb.stats()
    assert sorted(row) == sorted(LEGACY_STATS) and row["wins"] == 1
    assert paper.fill_basis(t) is None
    src = paper.Book(summit.FILL, {}, DAY)
    src.trades.append(paper.ClosedTrade(pnl_pts=6., pnl_rs=390.))
    assert sorted(src.stats()) == sorted(LEGACY_STATS)
    empty = paper.Book("trial_entry", {}, DAY)
    assert sorted(empty.stats()) == sorted(LEGACY_STATS)


# ── fallbacks, one leg at a time ───────────────────────────────────────────────────────────────────────────────────
def test_buy_fallback_to_the_top_quote_is_named_and_marks_the_cash_estimated():
    cb, _, held, t = _round_trip(asks=((100., 130),))
    assert (held["fill_in"], t["fill_out"]) == ("touch", "sweep")
    b = paper.fill_basis(t)
    assert b == dict(buy="top quote", sell="order book", text="buy top quote · sell order book", estimated=True,
                     unpriced=False)
    a = cb.stats()["acct"]
    assert a["legs"] == {"sweep": 1, "touch": 1, "ltp": 0} and a["estimated"] is True and a["reconciled"] is True


def test_sale_fallback_to_the_top_quote_is_named_and_marks_the_cash_estimated():
    cb, _, held, t = _round_trip(bids=((99., 130),))
    assert (held["fill_in"], t["fill_out"]) == ("sweep", "touch")
    assert paper.fill_basis(t)["text"] == "buy order book · sell top quote" and paper.fill_basis(t)["estimated"] is True
    a = cb.stats()["acct"]
    assert a["legs"] == {"sweep": 1, "touch": 1, "ltp": 0} and a["estimated"] is True and a["unpriced"] == 0


def test_buy_with_no_quote_is_the_rule_price_and_is_counted_unpriced():
    cb, _, held, t = _round_trip(spoil_buy="no quote")
    assert held["fill_in"] == "ltp" and held["fill_entry"] == 97.
    b = paper.fill_basis(t)
    assert b["buy"] == "no quote (rule price)" and b["estimated"] is True and b["unpriced"] is True
    a = cb.stats()["acct"]
    assert a["legs"]["ltp"] == 1 and a["unpriced"] == 1 and a["estimated"] is True


def test_sale_with_no_quote_is_the_rule_price_and_is_counted_unpriced():
    cb, _, held, t = _round_trip(exit_px=90., quote=False)
    assert (held["fill_in"], t["fill_out"], t["unpriced"]) == ("sweep", "ltp", True)
    b = paper.fill_basis(t)
    assert b["text"] == "buy order book · sell no quote (rule price)" and b["estimated"] and b["unpriced"]
    a = cb.stats()["acct"]
    assert a["legs"] == {"sweep": 1, "touch": 0, "ltp": 1} and a["unpriced"] == 1
    assert a["losses"] == 1 and a["net_rs"] == pytest.approx(t["net_rs"]) and a["reconciled"] is True


def test_an_open_position_names_its_buy_leg_only():
    ctx, q, pos = _market(asks=((100., 130),))
    policy, cb = _account(DAY)
    held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    assert paper.fill_basis(held) == dict(buy="top quote", sell=None, text="buy top quote", estimated=True,
                                          unpriced=False)
    assert "acct" not in cb.stats()                                    # nothing is closed yet: no aggregate to claim


# ── a recovery adjustment and a mixed ledger ───────────────────────────────────────────────────────────────────────
def test_recovery_adjustment_is_identified_separately_and_the_cash_still_reconciles():
    cb, policy, _, first = _round_trip()                               # a normal loss of 1,576.25
    cb, policy, _, second = _round_trip(book=cb, policy=policy, exit_px=110.)
    second["adjustment"] = "recovery"                                  # what conductor._follow writes on a lost source
    a = cb.stats()["acct"]
    assert (a["trades"], a["wins"], a["losses"]) == (1, 0, 1)          # the adjustment is neither a win nor a loss
    assert (a["adj_n"], a["adj_rs"]) == (1, second["net_rs"])
    assert a["net_rs"] == pytest.approx(first["net_rs"])
    assert a["day_rs"] == pytest.approx(first["net_rs"] + second["net_rs"], abs=.005)
    assert a["open_rs"] + a["net_rs"] + a["adj_rs"] + a["legacy_rs"] == pytest.approx(cb.capital, abs=.005)
    assert a["reconciled"] is True and a["residual_rs"] == 0.
    assert truefill.legs(cb.trades) == {"sweep": 2, "touch": 0, "ltp": 0} == a["legs"]    # same count as the header
    legacy = cb.stats()
    assert (legacy["trades"], legacy["wins"]) == (2, 2)                # the legacy count is untouched (source points)


def test_cash_that_does_not_add_up_is_reported_and_never_smoothed_over():
    cb, _, _, t = _round_trip()
    cb.capital = round(cb.capital + 250., 2)                           # cash moved by something no trade explains
    a = cb.stats()["acct"]
    assert a["reconciled"] is False and a["residual_rs"] == 250.
    cb, _, _, t = _round_trip()
    t["net_rs"] = None                                                 # an unknown result is not a zero
    a = cb.stats()["acct"]
    assert a["net_rs"] is None and a["day_rs"] is None and a["reconciled"] is None and a["residual_rs"] is None
    assert (a["wins"], a["losses"], a["flat"], a["unknown"]) == (0, 0, 0, 1)


def test_aggregate_is_recomputed_when_a_closed_trade_is_rewritten_and_is_a_private_copy():
    cb, _, _, t = _round_trip()
    first = cb.stats()["acct"]
    first["net_rs"] = 1.                                               # a reader annotating its copy
    assert cb.stats()["acct"]["net_rs"] == pytest.approx(-1576.25, abs=.005)
    t["net_rs"] = 10.
    assert cb.stats()["acct"]["wins"] == 1 and cb.stats()["acct"]["reconciled"] is False


# ── publication ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_variant_rows_carry_the_account_aggregate_and_follow_the_capital():
    from apex import table
    cb, _, _, t = _round_trip()
    src = paper.Book(summit.FILL, {}, DAY)
    books = {cb.name: cb, src.name: src}
    first, rows = engine_main._variant_part(books, None)
    out = {r["name"]: r for r in json.loads(first)}
    assert out["trial_summit"]["acct"]["losses"] == 1 and "acct" not in out[summit.FILL]
    again, rows2 = engine_main._variant_part(books, dict(variants=first, variant_rows=rows))
    assert again is first                                               # nothing changed: the kept text is reused
    cb.capital = round(cb.capital + 5., 2)
    third, _ = engine_main._variant_part(books, dict(variants=first, variant_rows=rows))
    moved = {r["name"]: r for r in json.loads(third)}["trial_summit"]
    assert moved["acct"]["reconciled"] is False and moved["acct"]["residual_rs"] == 5.
    assert third == table.dumps_part(sorted([cb.stats(), src.stats()], key=lambda s: -s["pnl_rs"]))


def test_published_closed_rows_carry_the_recorded_quote_age():
    """docs/183 C-02 row 5: the CSV had fill_in_age, the published row did not."""
    src = inspect.getsource(engine_main.Engine.publish)
    block = src[src.index('"trades": [{k: t.get(k) for k in ('):src.index("for t in (champ.trades[-25:]")]
    keys = set(re.findall(r'"(\w+)"', block))
    for k in ("true_fill", "fill_entry", "fill_exit", "fill_in", "fill_out", "fees_rs", "net_rs", "unpriced",
              "fill_in_why", "fill_out_why", "fill_in_age"):
        assert k in keys, k
    for k in ("entry", "exit", "pnl_pts", "pnl_rs", "ret_pct", "capital_after", "adjustment"):     # legacy, still there
        assert k in keys, k
    cols = inspect.getsource(paper)
    assert '"fill_in_why", "fill_out_why", "fill_in_age",' in cols      # the CSV column the published row now matches
    # a weaker buy records the age; an order-book buy records none (explicit unknown)
    _, _, held, t = _round_trip(asks=((100., 130),))
    assert t.get("fill_in_age") == pytest.approx(.1) and held["fill_in"] == "touch"
    _, _, held, t = _round_trip()
    assert t.get("fill_in_age") is None


@pytest.mark.parametrize("case,legs,estimated", [
    ("sweep", "buy order book · sell order book", False),
    ("buy touch", "buy top quote · sell order book", True),
    ("sell touch", "buy order book · sell top quote", True),
    ("sell ltp", "buy order book · sell no quote (rule price)", True),
])
def test_exit_log_names_each_leg_and_never_says_order_book_for_a_weaker_leg(case, legs, estimated):
    kw = {"buy touch": dict(asks=((100., 130),)), "sell touch": dict(bids=((99., 130),)),
          "sell ltp": dict(exit_px=90., quote=False)}.get(case, {})
    cb, _, _, t = _round_trip(**kw)
    text = engine_main.account_exit_note(t)
    assert legs in text and f"₹{t['net_rs']:+,.2f}" in text
    assert ("estimated" in text) is estimated
    assert "at order-book prices" not in text
    if estimated:
        assert "order-book prices" not in text
    else:
        assert text == " · account after charges ₹-1,576.25 (buy order book · sell order book)"
    old = dict(t)
    for k in ("true_fill", "net_rs", "fill_in", "fill_out"):
        old.pop(k, None)
    assert engine_main.account_exit_note(old) == ""                    # an older / source row adds nothing


def test_the_engine_no_longer_writes_the_blanket_order_book_claim():
    step = inspect.getsource(engine_main.Engine._conductor_step)
    assert "order-book prices" not in step                             # the old line said it for every true fill
    assert 'self.ev("EXIT" if champ else "COND-EXIT", conductor_exit_text(x, cb.capital))' in step
    cb, _, _, t = _round_trip()
    assert engine_main.conductor_exit_text(dict(t, src="c20_9y"), cb.capital) == (
        "CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 (rule price, before charges) · TEST exit · via c20_9y"
        " · account after charges ₹-1,576.25 (buy order book · sell order book) · capital ₹98,424")
    cb, _, _, t = _round_trip(day=BEFORE)                              # an older row: the line it always had
    assert engine_main.conductor_exit_text(dict(t, src="c20_9y"), cb.capital) == (
        "CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 · TEST exit · via c20_9y · capital ₹105,850")
    _, _, held, _ = _round_trip(asks=((100., 130),))
    assert engine_main.account_entry_note(held) == " · account paid 100.00 estimated (buy top quote)"
    _, _, held, _ = _round_trip()
    assert engine_main.account_entry_note(held) == " · account paid 100.17 (buy order book)"
    assert engine_main.account_entry_note(dict(entry=97.)) == ""
    # the sound already used the account's net on a true-fill trade (docs/183 says so): still the case
    assert 'audio.play("win" if (x["net_rs"] if x.get("true_fill") else x["pnl_pts"]) > 0 else "loss")' in step


@pytest.mark.parametrize("case,basis,estimated", [
    ("sweep", "net_order_book", False), ("buy touch", "net_estimated", True), ("sell ltp", "net_estimated", True),
    ("none", "net_order_book", False), ("older", "gross_source_prices", False),
])
def test_account_publisher_basis_follows_the_legs_actually_used(case, basis, estimated):
    kw = {"buy touch": dict(asks=((100., 130),)), "sell ltp": dict(exit_px=90., quote=False),
          "older": dict(day=BEFORE)}.get(case, {})
    if case == "none":
        cb = paper.Book("trial_summit", {}, DAY)
    else:
        cb, _, _, _ = _round_trip(**kw)
    row = engine_main.account_basis(cb, truefill.active(cb.day))
    assert row["basis"] == basis and row["estimated"] is estimated
    assert row["acct"] == cb.stats().get("acct")
    assert row["open_fill_in"] is None


def test_account_publisher_marks_an_open_position_bought_on_a_weaker_leg():
    ctx, q, pos = _market(asks=((100., 130),))
    policy, cb = _account(DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    row = engine_main.account_basis(cb, True)
    assert row["open_fill_in"] == "touch" and row["estimated"] is True and row["basis"] == "net_estimated"
    view = inspect.getsource(engine_main.Engine._conductor_view)
    assert "**account_basis(b, truefill.active(self.day), active)" in view
    assert 'basis="net_order_book" if truefill.active(self.day)' not in view


def test_missing_strict_funded_balance_stays_unknown():
    """The stricter all-in ledger (summit_net) is separate evidence: when a leg is missing its balance is None, and
    the account aggregate never fills it in."""
    from apex.engine import summit_net
    cb, _, _, t = _round_trip()
    assert "funded" not in t                                           # the constructed account is outside the ledger
    assert summit_net.balance(cb.trades) is None
    t["funded"] = dict(missing="exit timing or bid coverage", start=100000.)
    assert summit_net.balance(cb.trades) is None
    a = cb.stats()["acct"]
    assert "funded" not in json.dumps(a) and a["reconciled"] is True   # the cash bridge is the paper account's own
    view = inspect.getsource(engine_main.Engine._conductor_view)
    assert "funded_net=round(net_cash-config.START_CAPITAL, 2) if net_cash is not None else None" in view


# ── the engine's rows on the real page (integration: publisher -> wire -> app.js render functions) ─────────────────
def _published(cb, policy):
    """What the engine puts on the wire for this account, built by the engine's own code: the stats row, the closed
    rows through the publish whitelist, the variants part and the four-account row from Engine._conductor_view."""
    import types
    from apex import table
    src = inspect.getsource(engine_main.Engine.publish)
    block = src[src.index('"trades": [{k: t.get(k) for k in ('):src.index("for t in (champ.trades[-25:]")]
    keys = re.findall(r'"(\w+)"', block)[1:]                          # [0] is the "trades" key itself
    assert keys[0] == "time_in" and "net_rs" in keys
    cond = types.SimpleNamespace(features=("entry",), policy="summit", summit_fault=None, members=[], reason="",
                                 asof=None, refused=[], _ui_activity={})
    eng = types.SimpleNamespace(conductor=cond, books={conductor.BOOK: cb}, champion=conductor.BOOK, day=cb.day,
                                shadow_conductors={}, _account_faults={}, now_s=161., ctx={"now_s": 161.},
                                _safe=lambda name, fn, default=None: fn(), _fault=lambda name: None)
    view = engine_main.Engine._conductor_view(eng)
    row = next(r for r in view["parallel"] if r["book"] == conductor.BOOK)
    variants, _ = engine_main._variant_part({cb.name: cb}, None)
    wire = dict(book=cb.stats(), trades=[{k: t.get(k) for k in keys} for t in cb.trades[-25:]][::-1], row=row,
                variants=json.loads(variants), event=engine_main.conductor_exit_text(cb.trades[-1], cb.capital))
    return json.loads(table.dumps_part(wire))


def _engine_case(name, day=DAY, second=None, expect=None, **kw):
    policy, _ = _account(day)
    cb = paper.Book(conductor.BOOK, {}, day)
    cb, policy, _, t = _round_trip(book=cb, policy=policy, day=day, **kw)
    if second is not None:
        cb, policy, _, t2 = _round_trip(book=cb, policy=policy, day=day, **second)
        t2["adjustment"] = "recovery"
    out = _published(cb, policy)
    out.update(name=name, expect=expect or {})
    return out


def test_the_page_shows_the_engines_own_rows_as_one_story(tmp_path, monkeypatch):
    """The rows the engine code produces, through the publish whitelist and JSON, into the real app.js render
    functions (tests/ideas184_accounts.cjs --cases). Unit tests on either side alone would not catch a key that is
    computed but never published, or published under another name."""
    import os
    import shutil
    import subprocess
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)          # as the live launcher runs: four accounts published
    # 28 Dec: the page has called the engine's "rule price" the "signal price" and its "top quote" the "best price"
    # since 26 Dec (docs/196 point 8); the
    # engine's own words in a row (basis text, the exit line) are unchanged and are checked further up in this file.
    cases = [
        _engine_case("worked example, both legs through the order book", expect={
            # 25 Dec: results are whole rupees on the page, the exact figure is the tooltip
            "receipt": ['<b class="rs down" title="\u2212\u20b91,576.25">\u2212\u20b91,576</b>', "signal price +\u20b95,850 \u00b7 +6.00 pts",
                        "\u20b997,663 paid for premium", "\u20b968 buy charge", "\u20b997,730 debited"],
            "flat": ["\u20b998,424 ready", "1 trade today, 0 won \u00b7 1 lost after charges"],
            "headline": ['>\u2212\u20b91,576 today</span>', 'title="After charges'],
            "summary": ["1 trade \u00b7 0 won \u00b7 1 lost", "Cash checked"],
            "card": ["1 closed \u00b7 1 lost \u00b7 0 won", "-\u20b91,576.25", "cash reconciles", "1 rule gain → cash loss"],
            "cards": ["P&amp;L after charges at order-book prices, closed trades"]}),
        _engine_case("buy at the top quote", asks=((100., 130),), expect={
            "receipt": ["buy best price \u00b7 sell order book", "buy packet age 0.1 s, quote age unverified"],
            "cards": ["1 leg not through the order book"]}),
        _engine_case("sale at the top quote", bids=((99., 130),), expect={
            "receipt": ["buy order book \u00b7 sell best price"]}),
        _engine_case("sale with no quote", exit_px=90., quote=False, expect={
            "receipt": ["buy order book \u00b7 sell no quote (signal price)", "no quote for the contract"],
            "card": ["1 unpriced"]}),
        _engine_case("purchase with no quote", spoil_buy="no quote", expect={
            "receipt": ["buy no quote (signal price) \u00b7 sell order book"]}),
        _engine_case("recovery adjustment after a normal loss", second=dict(exit_px=110.), expect={
            "summary": ["2 trades \u00b7 0 won \u00b7 1 lost", "1 adjustment", "Cash checked"],
            "card": ["cash reconciles \u00b7 1 adjustment"]}),
        _engine_case("older session (22 Dec): rule prices, as before", day=BEFORE),
    ]
    worked = cases[0]
    assert worked["row"]["basis"] == "net_order_book" and worked["row"]["estimated"] is False
    assert worked["row"]["gross"] == worked["row"]["capital_change"] == -1576.25
    assert worked["row"]["acct"] == worked["book"]["acct"] == worked["variants"][0]["acct"]
    assert worked["trades"][0]["fill_in_age"] is None and cases[1]["trades"][0]["fill_in_age"] == 0.1
    assert cases[1]["row"]["basis"] == "net_estimated" and cases[1]["row"]["estimated"] is True
    assert cases[-1]["row"]["basis"] == "gross_source_prices" and cases[-1]["row"]["acct"] is None
    assert "acct" not in cases[-1]["book"] and cases[-1]["trades"][0]["true_fill"] is None
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    path = tmp_path / "cases.json"
    path.write_text(json.dumps(cases), encoding="utf-8")
    here = os.path.dirname(os.path.abspath(__file__))
    run = subprocess.run([node, os.path.join(here, "ideas184_accounts.cjs"), "--cases", str(path)],
                         capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-6000:]
    assert "PASS ideas184_accounts: 19 checks (with engine-produced rows)" in run.stdout
