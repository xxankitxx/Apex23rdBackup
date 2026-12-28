"""Generated publication boundaries. No table, workers or market inputs."""
from collections import Counter
from datetime import datetime
from types import SimpleNamespace as NS

import numpy as np
import pytest

from apex import engine_main as em, table


class Snapshot(dict):
    """Count column acquisitions independently of row reads."""

    def __init__(self, **columns):
        super().__init__(columns)
        self.reads = Counter()

    def __getitem__(self, field):
        self.reads[field] += 1
        return super().__getitem__(field)


@pytest.fixture
def engine(monkeypatch):
    monkeypatch.setattr(em, "event_today", lambda *_: None)
    e = em.Engine.__new__(em.Engine)
    e.day = e.w0 = "2026-12-22"
    e.now_dt, e.now_s = datetime(2026, 12, 22, 10), 1_800_000_000.
    e.mode, e.champion, e.books, e.ctx, e.lstate = "sim", "A", {}, {}, {}
    e.events, e.oi_hist, e.iv_hist, e.key, e.opts = [], [], [], {}, []
    e.t = NS(c=lambda k: 0)
    e.m = NS(snap=Snapshot(), ltp=None, change=lambda *_: None)
    e.heroes = lambda: []
    e.pressure = NS(view=lambda *_: None, chain_view=lambda *_: None)
    e.straddle = e.bank = e.lag = e.force = e.guard = NS(view=lambda *_: None)
    e.gex = NS(v=None)
    e._slow_parts = lambda: {}
    e._safe = lambda name, fn, default=None: fn()
    for name in ("domino w1 loop_ms atm_iv_interp engine_ok_s last_reason advisors fut_id "
                 "_day_hi _day_lo eplog gates spot_id").split():
        setattr(e, name, None)
    e.frames = []
    e.blob = NS(write_state=lambda state, raw: e.frames.append(state))
    return e


def test_health_column_lifetime_and_boundaries(engine):
    e = engine
    seconds = e.now_s
    e.spot_id = 0
    e.opts = [dict(id=i, rr=("CE" if i % 2 else "PE"), expiry=e.w0) for i in range(1, 151)]
    e.opts += [dict(id=600, rr="CE", expiry="other"), dict(id=601, rr="other", expiry=e.w0)]
    e.heroes = lambda: [(3, "CE", 25100), (2, "PE", 25000)]
    stamps = np.full(151, seconds)
    stamps[1:5] = [seconds - 60, seconds - 301, seconds - 360, seconds - 59.999]
    snap = Snapshot(ltt=stamps, recv_ns=[int((seconds + .3) * 1e9)])
    got = e._health_published(snap)
    assert got == dict(ce_live=.97, pe_live=.99,
                       frozen=["25100 CE 6 min", "25000 PE 5 min"], lag_s=.3, feed_sync=0)
    assert snap.reads == {"ltt": 1, "recv_ns": 1}
    replacement = Snapshot(ltt=np.full(151, seconds), recv_ns=[0])
    e.now_s += .999
    assert e._health_published(replacement) == got and not replacement.reads
    e.now_s = seconds + 1
    assert e._health_published(replacement) == dict(ce_live=1., pe_live=1., frozen=[], lag_s=None, feed_sync=0)
    assert replacement.reads["ltt"] == 1


def test_no_print_field_for_filtered_rows_and_hero_only(engine):
    e = engine
    e.opts = [dict(id=1, expiry="later", rr="PE")]
    assert e.data_health({})["ce_live"] is None
    e.heroes = lambda: [(0, "PE", 24500)]
    assert e.data_health(dict(ltt=[e.now_s - 600]))["frozen"] == ["24500 PE 10 min"]
    with pytest.raises(KeyError, match="ltt"):
        e.data_health({})


def test_equity_columns_per_frame_and_wire_order(engine, monkeypatch):
    e = engine
    monkeypatch.setattr(em, "attach_quotes", lambda *_: None)  # Count only the display row reads.
    e.items = [dict(kind="eq", id=i, sym=f"S{i}") for i in (2, 1, 0)]
    e.key = {"S1|FUT": 4, "S0|FUT": 0}
    e.oi_hist = [(0., {4: 10., 0: 2.})]
    e.flow = NS(cls_b=[1]*3, cls_s=[2]*3, agg_b=[15.]*3, agg_s=[3.]*3)
    e.m.snap = Snapshot(ltp=[111., 202., np.nan], close=[100., 100., 90.], oi=[3, 0, 0, 0, 100])
    e.publish()
    rows = e.frames[-1]["eq"]
    assert e.m.snap.reads == {"ltp": 1, "close": 1, "oi": 1}
    expected = [dict(sym=f"S{i}", group=None, wn=None, wb=None, wf=None, id=i, fid=fid,
                     wtag=None, chg=chg, cls_b="REFILLING", cls_s="HOLDING", agg=12., fut_oi_chg=oi)
                for i, fid, chg, oi in [(2, None, None, None), (1, 4, 102., 90.), (0, 0, 11., 1.)]]
    assert table.dumps_part(rows) == table.dumps_part(expected)
    e.key.clear()
    e.m.snap = Snapshot(ltp=[102., 101., 100.], close=[100., 100., 100.])
    e.publish()
    assert [row["chg"] for row in e.frames[-1]["eq"]] == [0., 1., 2.]
    assert e.m.snap.reads == {"ltp": 1, "close": 1}
    assert rows == expected
    e.key["S0|FUT"] = 0
    with pytest.raises(KeyError, match="oi"):
        e.publish()
    assert len(e.frames) == 2

