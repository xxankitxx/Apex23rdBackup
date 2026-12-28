"""23 Dec (docs/179 F-01, F-18): a Conductor account books order-book prices and pays charges. Constructed quotes only."""
from datetime import datetime

import pytest

from apex import config
from apex.engine import conductor, paper, summit, truefill
from apex.engine.summit_entry import fees

DAY, BEFORE = "2026-12-23", "2026-12-22"
EXPIRY = "2026-12-29"
KEY = f"NIFTY|OPT|{EXPIRY}|25000|CE"
LOT = config.LOT_SIZE


def _market(day=DAY, asks=((100., 650), (100.5, 5000)), bids=((99., 650), (98.5, 5000))):
    q = dict(key=KEY, id=0, bid=bids[0][0], ask=asks[0][0], age=.1, ltp=97.)
    snap = dict(depth_ns=[100900000000], recv_ns=[100900000000], aqty=[asks[0][1]], bqty=[bids[0][1]],
                apx=[[p for p, _ in asks]], aq=[[n for _, n in asks]],
                bpx=[[p for p, _ in bids]], bq=[[n for _, n in bids]])
    ctx = dict(now_s=101., now_dt=datetime(int(day[:4]), int(day[5:7]), int(day[8:]), 10), by_key={KEY: q},
               entry_snap=snap, entry_fid=None, fut=25000., spot=25000., w0=EXPIRY)
    # the source book bought on a print of 97, below the 99 bid: a price no buyer of size was offered
    pos = dict(key=KEY, id=0, strike=25000., rr="CE", entry=97., entry_ask=100., entry_bid=99., dir=1, lots=1,
               qty=LOT, expiry=EXPIRY, trigger_t=100., t_in=101., time_in="10:00:00", best_prem=97.)
    return ctx, q, pos


def _account(day, capital=100000.):
    order = list(dict.fromkeys((*config.VARIANTS, "summit_turn")))
    policy = conductor.AdaptiveConductor(day, order, "summit", "trial_summit", log_dir="")
    cb = paper.Book("trial_summit", {}, day)
    cb.capital = capital
    return policy, cb


def test_switch_is_dated():
    assert truefill.active(DAY) and truefill.active("2027-01-04") and not truefill.active(BEFORE)


def test_buy_walks_the_asks_for_the_whole_all_in_quantity_and_funds_the_charges():
    ctx, q, pos = _market()
    qty, px, fee, basis = truefill.buy(ctx, q, pos, 100000., DAY)
    assert basis == "sweep" and qty % LOT == 0
    assert px == pytest.approx((650 * 100. + (qty - 650) * 100.5) / qty) and px > q["ask"] > pos["entry"]
    assert fee == pytest.approx(fees(qty, qty * px, True, DAY))
    assert qty * px + fee <= 100000. < (qty + LOT) * 100. + fee      # the largest order the cash pays for


def test_buy_falls_to_the_best_ask_when_the_visible_levels_do_not_cover_it():
    ctx, q, pos = _market(asks=((100., 130),))
    qty, px, fee, basis = truefill.buy(ctx, q, pos, 100000., DAY)
    assert (basis, px) == ("touch", 100.) and qty * px + fee <= 100000.


@pytest.mark.parametrize("spoil", ["no quote", "stale quote", "blackout"])
def test_buy_without_a_fresh_quote_is_the_source_print_and_says_so(spoil):
    ctx, q, pos = _market()
    if spoil == "stale quote":
        q["age"] = 9.
    if spoil == "blackout":
        ctx["blackout"] = {"on": True}
    qty, px, fee, basis = truefill.buy(ctx, None if spoil == "no quote" else q, pos, 100000., DAY)
    assert (basis, px) == ("ltp", 97.) and qty * px + fee <= 100000.


def test_buy_that_cannot_pay_for_one_lot_is_refused():
    ctx, q, pos = _market()
    assert truefill.buy(ctx, q, pos, 100. * LOT, DAY) is None        # the price fits, the charges do not
    assert truefill.buy(ctx, q, pos, 0., DAY) is None


def test_account_books_its_own_fill_and_its_capital_moves_after_charges():
    ctx, q, pos = _market()
    policy, cb = _account(DAY)
    held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    assert held["true_fill"] and held["fill_in"] == "sweep"
    assert held["entry"] == 97. == pos["entry"]                       # the rules still read the source's price
    assert held["fill_entry"] > 100. and held["qty"] == held["lots"] * LOT
    qty, paid = held["qty"], held["fill_entry"]
    ctx["now_s"] = 160.
    q.update(ltp=103.)
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    t = paper.close_trade(cb, ctx, 103., "TEST exit", q)              # the source's print was 103, the bid is 99
    sold = (650 * 99. + (qty - 650) * 98.5) / qty
    assert t["fill_out"] == "sweep" and t["fill_exit"] == pytest.approx(sold)
    assert t["exit"] == 103. and t["pnl_rs"] == round(6. * qty, 2) and t["ret_pct"] > 0      # unchanged meaning
    charges = fees(qty, qty * paid, True, DAY) + fees(qty, qty * sold, False, DAY)
    assert t["fees_rs"] == pytest.approx(charges, abs=.02)
    assert t["net_rs"] == pytest.approx((sold - paid) * qty - charges, abs=.03) and t["net_rs"] < 0
    assert cb.capital == pytest.approx(100000. + t["net_rs"]) and t["capital_after"] == cb.capital
    assert t["unpriced"] is False and truefill.legs(cb.trades) == {"sweep": 2, "touch": 0, "ltp": 0}


def test_sale_with_no_quote_is_counted_as_unpriced_and_still_pays_charges():
    ctx, q, pos = _market()
    policy, cb = _account(DAY)
    held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    ctx["now_s"] = 160.
    t = paper.close_trade(cb, ctx, 90., "TEST stale exit", None)
    assert (t["fill_out"], t["fill_exit"], t["unpriced"]) == ("ltp", 90., True)
    assert t["net_rs"] == pytest.approx((90. - held["fill_entry"]) * held["qty"] - t["fees_rs"], abs=.02)
    assert truefill.legs(cb.trades) == {"sweep": 1, "touch": 0, "ltp": 1}


def test_a_junk_bid_is_not_a_sale_price():
    ctx, q, pos = _market(bids=((40., 130),))
    policy, cb = _account(DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    ctx["now_s"] = 160.
    q.update(ltp=103., bid=40.)
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
    assert (t["fill_out"], t["fill_exit"]) == ("ltp", 103.)


def test_sale_at_the_best_bid_when_the_ladder_does_not_cover_the_quantity():
    ctx, q, pos = _market(bids=((99., 130),))
    policy, cb = _account(DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    ctx["now_s"] = 160.
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
    assert (t["fill_out"], t["fill_exit"]) == ("touch", 99.)


def test_a_sale_already_priced_through_the_bids_is_not_priced_twice():
    ctx, q, pos = _market()
    policy, cb = _account(DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    cb.pos["exit_basis"] = "visible_bid_vwap"
    ctx["now_s"] = 160.
    t = paper.close_trade(cb, ctx, 98.7, "SUMMIT take", None)
    assert (t["fill_out"], t["fill_exit"], t["unpriced"]) == ("sweep", 98.7, False)


def test_earlier_sessions_and_source_books_keep_the_old_rule():
    ctx, q, pos = _market(BEFORE)
    policy, cb = _account(BEFORE)
    held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    assert held["entry"] == 97. and "true_fill" not in held
    assert held["qty"] == config.all_in_lots(100000., 97.) * LOT
    ctx["now_s"] = 160.
    t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
    assert t["exit"] == 103. and t["pnl_rs"] == round(6. * held["qty"], 2) and "fees_rs" not in t
    assert truefill.legs(cb.trades) is None
    src = paper.Book(summit.FILL, {}, DAY)                             # a source book on the new day: untouched
    src.pos = dict(pos)
    ctx2, q2, _ = _market()
    ctx2["now_s"] = 160.
    s = paper.close_trade(src, ctx2, 103., "TEST exit", q2)
    assert s["exit"] == 103. and s["pnl_rs"] == round(6. * LOT, 2) and "true_fill" not in s


def test_a_weaker_basis_carries_its_reason_and_a_sweep_carries_none():
    """docs/181 section 2: when a leg is not priced through the order book the trade says why."""
    ctx, q, pos = _market()
    policy, cb = _account(DAY)
    held = policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    assert held["fill_in"] == "sweep" and "fill_in_why" not in held
    ctx["now_s"] = 160.
    t = paper.close_trade(cb, ctx, 90., "TEST stale exit", None)
    assert t["fill_out"] == "ltp" and "no quote for the contract" in t["fill_out_why"]

    ctx, q, pos = _market(bids=((40., 130),))                          # junk bid: the reason names it
    policy, cb = _account(DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    ctx["now_s"] = 160.
    q.update(ltp=103., bid=40.)
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    t = paper.close_trade(cb, ctx, 103., "TEST exit", q)
    assert t["fill_out"] == "ltp" and "best bid under half the last price" in t["fill_out_why"]

    why = []                                                            # the reason list never changes the price
    ctx, q, pos = _market()
    assert truefill.buy(ctx, None, pos, 100000., DAY, why) == truefill.buy(ctx, None, pos, 100000., DAY)
    assert why and why[0] == "no quote for the contract"
