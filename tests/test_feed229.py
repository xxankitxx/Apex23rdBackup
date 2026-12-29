"""In-memory packet parser checks. No sockets, market data, files or shared memory."""
from unittest.mock import patch

import numpy as np
import pytest

with patch("os.makedirs"):
    from apex import feed_core
    from apex.table import CTRL_DTYPE, ROW_DTYPE, Table


@pytest.fixture
def rows(monkeypatch):
    monkeypatch.setattr(feed_core, "SHAPE_ODD", {})
    table = Table.__new__(Table)
    table.rows = np.zeros(2, dtype=ROW_DTYPE)
    table.ctrl = np.zeros(1, dtype=CTRL_DTYPE)
    table.col = {k: table.rows[k] for k in ROW_DTYPE.names}
    return table


TOKENS = {"eq": {"42": 0}, "fo": {"42": 1}}


def _quote(bid, ask, fo=False):
    fields = ["4.1!42", 100, 101, 102, 99, 0, bid, 10, ask, 20, 1, 100]
    if fo:
        fields.extend([500, 0])
    return fields + [300, 20, 30, 0, 0, 0, 0, 1800000000, 98]


@pytest.mark.parametrize(("bid", "ask"), [(100,102), (100,0), (0,102), (None,102)])
def test_price_only_updates_cash_ltp_without_refreshing_retained_quote(rows, bid, ask):
    apply = feed_core.apply_packet
    assert apply(rows, TOKENS, _quote(bid, ask), 10) == 0
    assert apply(rows, TOKENS, _quote(110, 112, fo=True), 15) == 1
    before = rows.snapshot()
    for i in range(100):
        assert apply(rows, TOKENS, ["4.1!42", 100, 200+i, 0, 0, 0], 100+i) == 0
    cash, option = rows.snapshot()
    assert cash["ltp"] == 299 and cash["recv_ns"] == 10
    assert cash["ticks"] == 101 and cash["seq"] == 202
    assert rows.c("msgs") == rows.c("gseq") == 102
    assert feed_core.SHAPE_ODD == {"quote len 6":100}
    for k in ("bid", "ask", "bqty", "aqty", "ltt"):
        np.testing.assert_equal(cash[k], before[0][k])
    assert option.tobytes() == before[1].tobytes()
    assert apply(rows, TOKENS, _quote(105, 106), 250) == 0
    assert rows.rows[0]["recv_ns"] == 250 and rows.rows[0]["ask"] == 106


@pytest.mark.parametrize(("bid", "ask"), [(0,0), (None,None)])
def test_price_only_index_still_advances_and_invalid_price_does_not(rows, bid, ask):
    apply = feed_core.apply_packet
    for i, packet in enumerate((["4.1!42", 0, 55, 0, 0, 0], _quote(bid, ask),
                               ["4.1!42", 0, 234, 0, 0, 0]), 1):
        assert apply(rows, TOKENS, packet, i) == 0
        assert rows.rows[0]["recv_ns"] == i
    for bad in (None, 0, -1, float("nan"), float("inf")):
        assert apply(rows, TOKENS, ["4.1!42", 0, bad, 0, 0, 0], 400) == -1
    assert rows.rows[0]["ltp"] == 234 and rows.rows[0]["recv_ns"] == 3
    assert rows.c("msgs") == rows.c("gseq") == rows.rows[0]["ticks"] == 3
    assert rows.rows[0]["seq"] == 6
