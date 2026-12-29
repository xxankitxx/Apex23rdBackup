"""Read only fabricated rows. No gateway, live feed or shared memory is opened."""
from datetime import datetime, timezone
from types import SimpleNamespace

import numpy as np

from apex import gateway
from apex.table import ROW_DTYPE


def fake_feed(monkeypatch):
    rows = np.zeros(1, dtype=ROW_DTYPE)
    rows["recv_ns"] = int(datetime(2026, 12, 29, 19, tzinfo=timezone.utc).timestamp()) * 10**9
    rows["open"], rows["high"], rows["low"], rows["seq"] = 25100, 25110.125, 25000.75, 2
    table = SimpleNamespace(rows=rows, c=lambda name: 11)
    monkeypatch.setattr(gateway, "T", table)
    monkeypatch.setattr(gateway, "attach", lambda: None)
    return table


def test_dayrange_stamps_the_row_date_in_ist_and_maps_missing_prices(monkeypatch):
    table = fake_feed(monkeypatch)
    assert gateway.dayrange(0) == {
        "day": "2026-12-30", "version": 11, "open": 25100, "high": 25110.12, "low": 25000.75,
    }
    table.rows["open"], table.rows["high"], table.rows["low"] = np.nan, np.inf, 0
    assert all(gateway.dayrange(0)[k] is None for k in ("open", "high", "low"))
    table.rows["recv_ns"] = 0
    assert gateway.dayrange(0)["day"] is None


def test_dayrange_rejects_torn_rows_and_registry_changes(monkeypatch):
    table = fake_feed(monkeypatch)
    empty = gateway.dayrange(-1)
    assert all(v is None for v in empty.values())
    table.rows["seq"] = 3
    assert gateway.dayrange(0) == empty
    table.rows["seq"] = 4
    versions = iter((11, 12))
    table.c = lambda name: next(versions)
    assert gateway.dayrange(0) == empty

    class ChangingRow(dict):
        def copy(self):
            old = super().copy()
            self["seq"] += 2
            return old

    table.c = lambda name: 11
    table.rows = [ChangingRow({k: table.rows[k][0] for k in ROW_DTYPE.names})]
    assert gateway.dayrange(0) == empty
