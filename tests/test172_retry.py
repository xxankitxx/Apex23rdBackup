"""Generated private rows exercise the seqlock retry without waiting on a feed."""
from types import SimpleNamespace
import numpy as np
import pytest
from apex import table


@pytest.mark.parametrize("stride", [1, 2])
@pytest.mark.parametrize("n", [1, 3])
def test_retry_copies_whole_stabilized_rows(monkeypatch, n, stride):
    rows = np.zeros(9 * stride, dtype=table.ROW_DTYPE)[::stride]
    rows["seq"] = 4
    rows["seq"][:n] = 5
    rows["ltp"] = -1
    def complete(delay):
        assert delay == 0
        for i in range(n):
            rows["ltp"][i] = 100+i
            rows["recv_ns"][i] = 123456789+i
            rows["bpx"][i] = np.arange(5)+i
            rows["seq"][i] = 6
    monkeypatch.setattr(table, "time", SimpleNamespace(perf_counter=lambda: 1., sleep=complete))
    t = SimpleNamespace(rows=rows, SNAP_RETRY_S=0.)
    snap = table.Table.snapshot(t)
    assert t.last_torn == 0 and snap.tobytes() == rows.tobytes()
    rows["ltp"][0] = 200
    assert snap["ltp"][0] == 100.


def test_two_row_collision_one_stays_unavailable(monkeypatch):
    rows = np.zeros(3, dtype=table.ROW_DTYPE)
    rows["seq"] = [1, 3, 4]
    rows["ltp"] = 10
    calls = []
    def progress(delay):
        calls.append(delay)
        rows["ltp"][0] = 55
        rows["seq"][0] = 2
    monkeypatch.setattr(table, "time", SimpleNamespace(perf_counter=lambda: 1., sleep=progress))
    t = SimpleNamespace(rows=rows, SNAP_RETRY_S=0.)
    snap = table.Table.snapshot(t)
    assert calls == [0, 0, 0] and t.last_torn == 1
    assert list(snap["ltp"]) == [55, 0, 10] and np.isnan(snap["ttq"][1])
    assert rows["ltp"][1] == 10

