"""Synthetic comparison rows and cost invalidation. No engine startup or I/O."""
from types import SimpleNamespace

import pytest

from apex import config
from apex.engine import paper, summit_net
from apex.engine_main import Engine


def fill(mark):
    return paper.ClosedTrade(entry=100., exit=101., qty=1950, depth_net_estimate=mark,
                             funded={"qty": 65, "balance": config.START_CAPITAL + 5})


def test_summary_refresh_and_pending():
    b = paper.Book("trial_entry", {}, "2026-12-22")
    assert summit_net.dashboard_summary(b) == (None, 0, None)
    b.trades = [fill(5.), fill(6.)]
    totals, count, net = summit_net.dashboard_summary(b)
    assert (count, net) == (2, 11.)
    assert summit_net.dashboard_totals(b) is totals
    b.trades[0] = fill(8.)  # same revision, distinct object
    assert summit_net.dashboard_summary(b)[1:] == (2, 14.)
    b.trades[0].update(depth_net_estimate=None, depth_buy=10., key="Y", exit_trigger_t=2, t_out=3)
    assert summit_net.dashboard_summary(b)[1:] == (1, None)
    assert summit_net.dashboard_totals(b)["pending"] is None
    b.trades.reverse()
    assert summit_net.dashboard_totals(b)["pending"]["key"] == "Y"
    b.day = "2026-10-12"
    assert summit_net.dashboard_totals(b)["paper_net"] != totals["paper_net"]
    b.trades[1] = dict(fill(4.))
    assert summit_net.dashboard_summary(b)[1:] == (2, 10.)
    b.trades[1]["adjustment"] = True
    out, count, net = summit_net.dashboard_summary(b)
    assert (out["paper_net"], out["depth_subtotal"], count, net) == (None, 6., 1, None)
    b.trades.clear()
    assert summit_net.dashboard_summary(b) == (None, 0, None)


@pytest.mark.parametrize("mark", [None, 0., 7.2, True, float("inf"), "invalid"])
def test_account_summary_preserves_raw_marks_and_fault_isolation(mark, monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    e = Engine.__new__(Engine)
    e.day, e.now_s = "2026-12-22", 10.
    e.conductor = SimpleNamespace(features={"entry"}, members=[], asof="", reason="")
    e.books = {n: paper.Book(n, {}, e.day) for n in config.SUMMIT_LIVE_BOOKS}
    e.shadow_conductors = {n: True for n in config.SUMMIT_LIVE_BOOKS[1:]}
    faults = []
    e._fault = faults.append
    b = e.books["conductor"]
    b.trades = [fill(1.), fill(mark)]
    assert summit_net.dashboard_totals(b)["depth_count"] == (2 if mark in (0., 7.2) else 1)
    lead, *others = e._conductor_view()["parallel"]
    assert all(row["active"] and row["accounting"] is None for row in others)
    if mark == "invalid":
        assert faults == ["dashboard account conductor"]
        assert lead["unavailable"] == "Account data invalid"
        return
    assert not faults and lead["active"]
    assert lead["depth_priced"] == (1 if mark is None else 2)
    assert lead["depth_net"] == (None if mark is None else round(sum([1., mark]), 2))
    assert lead["funded_net"] == 5.
    # A consumer of a previous frame cannot poison the next one.
    lead["accounting"]["paper_count"] = -100
    assert e._conductor_view()["parallel"][0]["accounting"]["paper_count"] == 2
    b.trades[-1]["funded"]["missing"] = "invalid"
    changed = e._conductor_view()["parallel"][0]
    assert changed["funded_net"] is None and changed["funded_missing"] == "invalid"
