"""Generated fill and connection boundaries. No socket or live table."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from apex import breadth_live as cash
from apex.engine import summit_net


def _sale():
    book = SimpleNamespace(trades=[], day="2026-12-23")
    snap = dict(depth_ns=[100900000000], recv_ns=[100900000000],
                aqty=[5000], bqty=[5000], apx=[[100.]], aq=[[5000]],
                bpx=[[99.]], bq=[[5000]])
    ctx = dict(now_s=101., entry_snap=snap)
    quote = dict(id=0, key="held", age=.1, bid=99., ask=100.)
    trade = dict(key="held", t_in=101., trigger_t=100., qty=65)
    trade["funded"] = summit_net.buy(book, ctx, quote, trade)
    assert trade["funded"]["qty"] == 975
    ctx["now_s"] = 105.
    snap.update(depth_ns=[104900000000], recv_ns=[104900000000])
    return book, ctx, quote, trade


@pytest.mark.parametrize("change", [
    dict(t_out=103.), dict(t_out=106.), dict(exit_trigger_t=100.),
    dict(exit_trigger_t=False), dict(exit_trigger_t=float("nan")),
    dict(stale_exit=True), dict(unresolved=True), dict(late_source_exit=True)
])
def test_sale_does_not_invent_a_usable_exit(change):
    book, ctx, quote, trade = _sale()
    trade.update(change)
    sale = summit_net.sell(book, ctx, quote, trade)
    fixed = summit_net.depth_mark(ctx, quote, trade, buy=False)
    assert sale.get("missing") and "balance" not in sale and fixed is None


@pytest.mark.parametrize("change", [{}, dict(exit_trigger_t=101.), dict(t_out=105., exit_trigger_t=104.9)])
def test_unstaged_and_matching_requests_are_still_priced(change):
    book, ctx, quote, trade = _sale()
    trade.update(change)
    sale = summit_net.sell(book, ctx, quote, trade)
    assert sale["sell"] == 99. and sale["balance"] > 0
    assert summit_net.depth_mark(ctx, quote, trade, buy=False) == 99.


def test_missing_balance_cannot_be_restored_from_a_contradictory_record():
    assert summit_net.balance([dict(funded=dict(missing="invalid", balance=123.))]) is None


def test_cash_reader_clears_old_prices_during_disconnect_and_rejects_retired_callbacks():
    day = "2026-12-23"
    b = cash.Basket(day, {"A": (100., "index")}, {"A": "4.1!1"}, {"A": "A"})
    row = "NSE,A,1,2,2,2,10," + day + " 10:00:00,1SEC"
    t = cash.datetime.fromisoformat(day + "T10:00:00+05:30").timestamp()
    old = b.reset("Connecting")
    assert b.receive(row, old, t)
    new = b.reset("Connecting")
    assert not b.receive(row, old, t)
    snap = b.snapshot(t)
    assert not snap["av"] and not snap["fresh"] and snap["last_seen"]["A"] == t
    assert b.receive(row, new, t)
    assert b.snapshot(t)["av"]["A"][2] == 10


@pytest.mark.parametrize("still_live", [True, False])
def test_disconnect_lease_cannot_open_duplicate_reader(monkeypatch, still_live):
    b = cash.Basket("2026-12-23", {"A": (100., "index")}, {"A": "4.1!1"}, {"A": "A"})
    b.client = SimpleNamespace(connected=False, eio=SimpleNamespace(state="disconnecting"))
    guard = cash.ReaderGuard(b, {}, cash.threading.Event())
    guard.reader = SimpleNamespace(is_alive=lambda: False)
    worker = Mock()
    monkeypatch.setattr(cash.threading, "Thread", lambda **kw: worker)
    guard.maintain(100.)
    guard.maintain(102.)
    guard.maintain(161.99)
    worker.start.assert_not_called()
    if still_live:
        with pytest.raises(TimeoutError):
            guard.maintain(162.)
        worker.start.assert_not_called()
    else:
        b.client.eio.state = "disconnected"
        guard.maintain(162.)
        guard.maintain(163.)
        worker.start.assert_called_once()
        assert b.client is None


@pytest.mark.parametrize("clock", ["depth_ns", "recv_ns"])
@pytest.mark.parametrize("stamp", [104899999999, 105000000001])
def test_trade_event_rejects_depth_or_quote_from_outside_the_request(clock, stamp):
    book, ctx, quote, trade = _sale()
    trade.update(t_out=105., exit_trigger_t=104.9)
    ctx["entry_snap"][clock][0] = stamp
    assert "missing" in summit_net.sell(book, ctx, quote, trade)
    assert summit_net.depth_mark(ctx, quote, trade, buy=False) is None
