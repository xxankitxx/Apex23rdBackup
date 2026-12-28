"""Constructed rows and isolated accounts. No historical tape or running feed."""
from datetime import datetime
import math
import pickle
from types import SimpleNamespace as Box

import numpy as np
import pytest

from apex import config
from apex.engine import paper, summit, summit_entry as entry
from apex.engine.flow import Flow
from apex.engine.market import Market
from apex.engine.summit_policy import ManagedSummit, Peers
from apex.engine_main import Engine
from apex.table import Table, ROW_DTYPE


def test_calendar_and_lot_boundaries(monkeypatch):
    assert config.monthly_expiry(datetime(2026, 12, 30, 10)).isoformat() == "2027-01-25"
    assert config.all_in_lots(3191.50, 4.91) == 10
    assert config.slices(3510, "2026-10-30") == 1
    assert config.slices(3510, "2026-11-02") == 2
    assert config.slices(1755) == 1 and config.slices(1820) == 2
    monkeypatch.setenv("APEX_SUMMIT_LIVE", "typo")
    assert any("APEX_SUMMIT_LIVE" in item for item in config.validate())


def test_buy_fees_and_capped_move():
    s = dict(depth_ns=[101e9], apx=[[102.50]], aq=[[975]], bpx=[[102.45]], bq=[[975]])
    quote = dict(id=0, ask=102.50, bid=102.45)
    assert entry.friction(quote, s, 101, 100000)["units"] == 910
    s["aq"] = [[845]]
    assert entry.friction(quote, s, 101, 100000) is None
    assert entry.required_points(50, .8, .005) == pytest.approx(54.)
    assert entry.required_points(2, 0, 0) is None
    assert entry.required_points(2, 1.01, .1) is None
    assert not entry.finite(True)


def test_pressure_waits_for_depth_and_books_full_precision(monkeypatch):
    c = ManagedSummit("2026-12-21", list(config.VARIANTS)+["summit_turn"],
                      "trial_pressure", "pressure", log_dir=None)
    monkeypatch.setattr(c, "_log", lambda *a, **kw: None)
    p = dict(src=summit.ORB, key="held", entry=170., qty=585, pressure_at=100., t_in=80.,
             depth_buy=170., dir=1, strike=25000, rr="CE")
    b = Box(pos=p, trades=[], capital=100000., ctl={}, p={})
    o = dict(id=0, key="held", bid=159.30, ask=159.35, age=.1)
    snap = dict(bqty=[585], depth_ns=[100.6e9], bpx=[[159.30,159.25,100.]],
                bq=[[390,100,100]])
    ctx = dict(now_s=101.2, now_dt=datetime(2026,12,21,10), by_key={"held":o},
               entry_snap=snap, fut=25000.)
    assert c._own_exit(b, {}, ctx, summit.ORB) is None
    assert p["pressure_at"] == 100.
    snap["depth_ns"] = [101.1e9]
    _, t = c._own_exit(b, {}, ctx, summit.ORB)
    assert t["exit"] == pytest.approx((390*159.3+100*159.25+95*100)/585)
    assert t["pnl_rs"] == round(390*159.3+100*159.25+95*100-585*170., 2)
    assert t["depth_net_estimate"] < t["pnl_rs"]
    assert b.capital == 100000 + t["pnl_rs"]


@pytest.mark.parametrize("prices,sizes", [
    ([99], [650]), ([100], [math.nan]), ([100], [math.inf]), ([100], [650.5]),
    ([100,101], [65,585]), ([100,100], [65,585]), ([100,99], [65,520])])
def test_no_synthetic_quantity(prices, sizes):
    ctx = dict(now_s=102., entry_snap=dict(bqty=[650],depth_ns=[101e9],bpx=[prices],bq=[sizes]))
    assert entry.visible_bid(ctx, dict(id=0,bid=100.,ask=101.,age=.2), 650) is None


def test_midpoint_does_not_classify_print_and_window_uses_seconds(monkeypatch):
    monkeypatch.setattr(config, "MAX_ROWS", 1)
    m, flow = Market(), Flow(1)
    m.mid_rows = [0]
    def push(t, ask, px, qty):
        z = np.zeros(1, dtype=ROW_DTYPE)
        z["bid"], z["ask"], z["ltp"], z["ttq"] = 25000, ask, px, qty
        dt = t - m.now
        m.push(z, t)
        flow.update(m, dt)
    push(100., 25002, 25001., 100)
    push(100.1, 25001.9, 25001.9, 600)
    assert m.snap["ltp"][0] == pytest.approx(25000.95)
    assert flow.agg_b[0] > 0 and flow.agg_s[0] == 0 and flow.agg10_b[0] == 500
    push(110.05, 25002, 25001.9, 600)
    assert flow.agg10_b[0] == 500
    push(110.2, 25002, 25001.9, 600)
    assert flow.agg10_b[0] == 0


def test_torn_row_unavailable_healthy_neighbor_preserved():
    rows = np.zeros(2, dtype=ROW_DTYPE)
    rows["seq"] = [1,2]
    rows["ltp"] = [3,4]
    rows["recv_ns"] = [11,12]
    t = Box(rows=rows, SNAP_RETRY_S=0.)
    snap = Table.snapshot(t)
    assert t.last_torn == 1 and snap["ltp"].tolist() == [0.,4.]
    assert snap["recv_ns"].tolist() == [0,12] and np.isnan(snap["ttq"][0])
    assert rows["ltp"][0] == 3


def test_next_print_is_not_an_old_trade_with_a_new_quote():
    o = dict(ltp=103., age=.05, ltt=99.)
    assert not paper._post_trigger_print(o, 100.1, 100.5)
    assert not paper._post_trigger_print(dict(o,age=-.2), 100.1, 100.5)
    assert paper._post_trigger_print(dict(o,ltt=101.), 100.1, 101.1)


def test_async_checkpoint_reads_frozen_indexes(tmp_path):
    engine = Engine.__new__(Engine)
    engine.day = "2026-12-21"
    engine.summit_entry, engine.summit_peers = entry.EntryTape(), Peers()
    engine.summit_entry.frames[100] = entry.Frame(100, 25000., {"A":(1.,2.,3.)})
    engine.summit_entry.times.append(100)
    engine.summit_entry.last = 100
    engine.summit_peers.rows[100] = (1., 2., {})
    engine._warm_path = lambda day: str(tmp_path/"warm.pkl")
    engine.now_s, engine.regime = 100., {}
    engine.fut_hist = engine.fspot_hist = engine.spot_hist = engine._basis_f = []
    engine._day_hi = engine._day_lo = engine.day_state = engine._basis_med = None
    engine.impulse = engine.impulse_f = Box(dump=lambda: {})
    engine._save_warm()
    engine.summit_peers.rows.clear()
    engine.summit_entry.frames.clear()
    engine.summit_entry.times.clear()
    engine._warm_writer.join(3)
    assert not engine._warm_writer.is_alive()
    st = Engine._read_warm(str(tmp_path/"warm.pkl"))
    engine._restore_summit(st["summit_v2"])
    assert engine.summit_entry.frames[100].quotes["A"] == (1.,2.,3.)
    assert list(engine.summit_entry.times) == [100]
    assert engine.summit_peers.rows == {100:(1.,2.,{})}


def test_restart_same_day_registry_and_policy():
    def make():
        e = Engine.__new__(Engine)
        e.day, e.key = "2026-12-21", {"A":0}
        e.summit_entry, e.summit_peers, e.summit_chain = entry.EntryTape(), Peers(), summit.ChainHist()
        e.conductor = Box(features=frozenset(["entry"]), _entry_notes={}, _entry_review=[])
        return e
    old = make()
    old.summit_peers.rows[100] = (1.,2.,{})
    old.summit_entry.frames[100] = entry.Frame(100, 25000, {})
    old.summit_chain.add(100, [dict(key="K")])
    old.conductor._entry_notes[("A","B",100)] = {"action":"keep"}
    old.conductor._entry_review.append((100, 60, "A", "B", {}))
    st = pickle.loads(pickle.dumps(old._summit_warm()))
    new = make()
    new._restore_summit(st)
    assert new.summit_entry.frames == old.summit_entry.frames
    assert new.summit_peers.rows == old.summit_peers.rows
    assert new.summit_chain.before(101) == old.summit_chain.before(101)
    assert new.conductor._entry_notes == old.conductor._entry_notes
    assert new.conductor._entry_review == old.conductor._entry_review
    bad = make()
    bad.key["A"] = 1
    bad.conductor.features = frozenset(["plan","entry"])
    bad._restore_summit(st)
    assert not bad.summit_peers.rows and not bad.conductor._entry_notes
    other = make()
    other.day = "2026-12-22"
    other._restore_summit(st)
    assert not other.summit_entry.frames
