"""Guard the engine shortcuts against shared memory aliasing and stale session clocks."""
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pytest

from apex.engine import paper
from apex.table import ROW_DTYPE, copy_rows


@pytest.mark.parametrize("stride", [1, 2])
def test_feed_snapshot_has_identical_bytes_and_no_shared_fields(stride):
    rows = np.zeros(8, dtype=ROW_DTYPE)[::stride]
    buf = np.random.default_rng(21).bytes(rows.nbytes)
    rows[:] = np.frombuffer(buf, dtype=ROW_DTYPE)
    snap = copy_rows(rows)
    assert snap.dtype == rows.dtype and snap.shape == rows.shape
    assert snap.tobytes() == rows.tobytes() and not np.shares_memory(rows, snap)
    rows["seq"] = 0
    assert snap.tobytes() == buf


@pytest.mark.parametrize("stamp,allowed", [
    ("2026-12-04T15:14:59", True), ("2026-12-04T15:15:00", False),
    ("2026-12-07T15:29:59", True), ("2026-12-07T15:30:00", False),
    ("2026-12-21T09:24:59", False), ("2026-12-21T09:25:00", True),
])
def test_session_clock_reused_only_for_same_step(stamp, allowed):
    book = SimpleNamespace(p={}, pos=None, ctl={})
    now = datetime.fromisoformat(stamp)
    expiry = "2026-12-21"
    ctx = dict(now_dt=now, w0=expiry, episode={}, domino={}, blackout=dict(on=True))
    # The blackout makes the next existing check observable without generating a signal.
    for dt in (None, now, now.replace(hour=8 if allowed else 12)):
        if dt:
            ctx["_entry_clock"] = paper.entry_clock(dt, expiry)
        fire, reason = paper.evaluate_entry(book, ctx, {})
        assert not fire
        assert reason.startswith("DATA GAP" if allowed else "outside entry window")
    clock = paper.entry_clock(now, expiry)
    assert clock[3] == (stamp[:10] == expiry)
    assert clock[4] == now.hour * 60 + now.minute
