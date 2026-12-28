"""25 Dec 2026 (docs/193 section 7, owner: "Yes, record it"): the price on offer at the signal is saved with every trade and
every signal that lapsed. Record only: what is bought, when, and at what price is unchanged."""
import csv
import json

import pytest

from apex import config
from apex.engine import conductor, paper
from tests.test_c5_fills_lock import OPT, _book, _ctx, _held, _q


def _signal(b, s=1000.0, quote=None):
    c = _ctx(25201.0, now_s=s)
    assert paper.evaluate_entry(b, c, [])[0]
    paper.request_entry(b, c, _q(150.0, age=0.05) if quote is None else quote, "t")


def test_a_trade_keeps_the_price_on_offer_at_its_signal():
    b = _book(); _signal(b)
    pos, _ = paper.try_fill_entry(b, _held(25201.0, 1000.4, ltp=153.0, age=0.1))
    assert (pos["trigger_bid"], pos["trigger_ask"], pos["trigger_quote_age"]) == (149.8, 150.2, 0.05)
    assert pos["entry"] == 153.0 and pos["entry_ask"] == 153.2 and pos["ask_slip"] == 3.0


@pytest.mark.parametrize("ask", [None, 0.0, float("nan")])
def test_a_missing_price_is_left_empty_and_the_trade_is_taken_as_before(ask):
    b = _book(); _signal(b, quote=dict(_q(150.0, age=0.05), ask=ask))
    pos, _ = paper.try_fill_entry(b, _held(25201.0, 1000.4, ltp=153.0, age=0.1))
    assert pos["entry"] == 153.0 and pos["trigger_ask"] is None and pos["ask_slip"] is None and pos["trigger_bid"] == 149.8


def test_a_signal_that_lapsed_is_kept_with_both_prices():
    b = _book(); _signal(b)
    t = 1000.0 + config.ENTRY_FILL_MAX_S + 0.1
    pos, why = paper.try_fill_entry(b, _held(25201.0, t, ltp=151.0, age=9.0))
    assert pos is None and why.startswith("entry lapsed")
    (row,) = b.ctl["lapsed_signals"]
    assert (row["t"], row["key"], row["trigger_ask"], row["ask"], row["waited_s"]) == (1000.0, OPT["key"], 150.2, 151.2, 3.1)
    saved = json.loads(json.dumps(b.to_json()))
    assert row["why"] and saved["lapsed_signals"] == [row]
    assert paper.Book.from_json(saved).ctl["lapsed_signals"] == [row]                     # a restart in the day keeps them


def test_a_lapse_with_no_quote_left_and_a_long_day_of_lapses():
    b = _book()
    for i in range(paper.LAPSED_KEEP + 5):
        b.ctl["pending_entry"] = {"t": float(i), "time": "10:00:00", "key": OPT["key"], "ctl": {}, "trigger_ask": 1.0 + i}   # as restored from an older file: fields may be absent
        assert paper.try_fill_entry(b, dict(_ctx(25201.0, now_s=i + 60.0), by_key={}))[0] is None
    rows = b.ctl["lapsed_signals"]
    assert len(rows) == paper.LAPSED_KEEP and rows[-1]["ask"] is None and rows[-1]["t"] == paper.LAPSED_KEEP + 4


def test_a_request_saved_before_this_change_still_fills():
    b = _book(); _signal(b)
    for k in ("trigger_ask", "trigger_bid", "trigger_quote_age"):
        b.ctl["pending_entry"].pop(k)
    pos, _ = paper.try_fill_entry(b, _held(25201.0, 1000.4, ltp=153.0, age=0.1))
    assert pos["entry"] == 153.0 and pos["trigger_ask"] is None and pos["ask_slip"] is None


def test_the_accounts_copy_and_the_trade_file_carry_it():
    b = _book(); _signal(b)
    pos, _ = paper.try_fill_entry(b, _held(25201.0, 1000.4, ltp=153.0, age=0.1))
    assert conductor._copy_position(pos)["trigger_ask"] == 150.2
    b.trades.append(dict(pos))
    with open(paper.write_trades_csv(b, "2026-10-21"), newline="", encoding="utf-8") as f:
        (row,) = csv.DictReader(f)
    assert (row["trigger_bid"], row["trigger_ask"], row["ask_slip"], row["trigger_quote_age"]) == ("149.8", "150.2", "3.0", "0.05")


def _saved(b):
    return json.loads(paper._books_text({b.name: b}, b.day))[b.name]


def test_an_ordinary_save_of_a_book_out_of_the_market_shows_a_new_lapse():
    b = _book()
    assert _saved(b)["lapsed_signals"] is None and _saved(b)["lapsed_signals"] is None      # the second from the kept text
    for n in (1, 2):
        b.ctl["pending_entry"] = {"t": float(n), "time": "10:00:00", "key": OPT["key"], "ctl": {}}
        paper.try_fill_entry(b, dict(_ctx(25201.0, now_s=n + 60.0), by_key={}))
        assert _saved(b) == json.loads(json.dumps(b.to_json())) and len(_saved(b)["lapsed_signals"]) == n


def test_an_ordinary_save_of_a_book_out_of_the_market_shows_the_noise_bands_new_side():
    b = _book()
    b.ctl["nb"] = ["2026-10-21", 25200.0, 0]
    assert _saved(b)["nb"][2] == 0
    b.ctl["nb"] = ["2026-10-21", 25200.0, 1]
    assert _saved(b)["nb"][2] == 1
    b.ctl["nb"][2] = -1
    assert _saved(b)["nb"][2] == -1
