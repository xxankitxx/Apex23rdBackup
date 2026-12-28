"""Generated state only. No broker, network, worker, saved data or engine."""
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch
from apex import breadth_live as bl, dashboard_anchors as da
from apex.option_swings import OptionSwings, _Contract, clock


DAY = "2026-12-22"
T = datetime(2026, 12, 22, 10, 0, tzinfo=bl.config.IST).timestamp()
KEY = DAY + "|25000|CE"


def test_observer_future_print_and_oi_receipt():
    it = dict(id=0, token=7, kind="opt", key="NIFTY|OPT|"+KEY, expiry=DAY,
              week=0, strike=25000, rr="CE")
    row = dict(ltp=91., avg=90., ttq=2500, recv_ns=int((T-.25)*1e9), ltt=T+da.AHEAD+.5,      # 25 Dec: up to AHEAD is a slow laptop clock
               bid=90., ask=92., oi=65, depth_ns=0)
    marks, samples = {}, {}
    assert not da.observations([it], [row], T, samples=samples, marks=marks)[0]
    assert not marks and not samples
    row["ltt"] = T-1.
    assert not da.observations([it], [row], T, opened=T)[0]
    assert da.observations([it], [row], T, samples=samples, marks=marks)[0][KEY] == (90.,2500)
    assert marks["25000|CE"] == [91.,T-1.] and samples[KEY][0] == 7
    a = da.Anchors.__new__(da.Anchors)
    a.items, a.open, a.month = [it], T-2700, DAY
    def view(stable=True):
        return a.market_context([row], [stable], T, DAY)
    assert not view()["oi"]
    for at in [0., T+1, T-5.01]:
        row["oi_recv_ns"] = int(at*1e9)
        assert not view()["oi"]
    row["oi_recv_ns"] = int((T-2.)*1e9)
    assert view()["oiClock"] == "field"
    assert view()["oi"][DAY]["25000|CE"] == [65,T-2.]
    assert not view(False)["oi"]
    row["oi"] = 0
    assert not view()["oi"]


def test_common_time_91_exact_minutes():
    track = _Contract(7)
    # Minimal generated cumulative end points from a linear per-minute price.
    for i in range(100):
        track.observe(i, 0, 100+i, 100+i/2, i+1, None)
    assert len(track.bars) == 45 and len(track.endpoints) == 91
    sw = OptionSwings()
    sw.tracks[KEY] = track
    def lines(age):
        return sw.common(99, [dict(start=clock(99-age))])[0]["lines"]
    for age in (44,45,89,90):
        assert lines(age)["25000|CE"] == 100+(99-age+98)/2
    assert lines(91) == {}
    track.endpoints[8] = None
    assert lines(90) == {} and lines(89)
    track.endpoints[8] = (-83,1,1)
    assert lines(90) == {}
    track.endpoints[98%91] = None
    assert lines(44) == {}


def test_no_common_across_token_or_volume_reset():
    for token, qty, generation in [(8,200,0), (7,10,0), (7,200,1)]:
        sw = OptionSwings()
        sw.update(0, DAY, 0, {KEY:(7,101,100,100)})
        sw.tracks[KEY].endpoints[0] = (0,100.,1)
        sw.update(60, DAY, generation, {KEY:(token,101,100,qty)})
        assert all(x is None for x in sw.tracks[KEY].endpoints)


def test_partial_coverage_gaps_and_recovery():
    b = bl.Basket(DAY, {"A":(60,"S"),"B":(40,"S")}, {"A":1,"B":2}, {"A":"A","B":"B"})
    gen = b.reset("Connecting")
    def msg(sym,sec):
        return f"NSE,{sym},99,101,100,100,2,{DAY} 10:00:0{sec},1SEC"
    assert b.receive(msg("A",0),gen,T+.1)
    assert not b.receive(msg("A",0),gen,T+.2)
    assert not b.receive("bad",gen,T)
    assert not b.receive(msg("C",0),gen,T)
    assert not b.receive(msg("B",6),gen,T)
    assert b.receive(msg("A",3),gen,T+3.2)
    partial=b.snapshot(T+3.3)
    assert partial["status"] == "Partial cash coverage"
    assert partial["fresh"] == 1 and partial["fresh_weight"] == 60.
    assert partial["cash_health"]["A"] == [2,3,1,"duplicate"]
    assert partial["av"]["A"] == [T,100.,4.]
    assert all(partial["stats"][k] == 1 for k in ("gaps","duplicate","malformed","unmapped","future"))
    assert b.receive(msg("B",3),gen,T+3.5)
    assert b.snapshot(T+3.6)["status"] == "Streaming"
    assert b.snapshot(T+9)["status"] == "No fresh cash candles"
    b.reset("Lost")
    assert not b.receive(msg("A",4),gen,T+4)
    result = b.snapshot(T+4)
    assert result["stats"]["retired"] == 1
    assert not result["cash_health"] and not result["av"] and not result["fresh"]


def test_guard_excludes_overlap_without_starting_any_worker():
    b = bl.Basket(DAY, {"A":(100,"S")}, {"A":1}, {"A":"A"})
    guard = bl.ReaderGuard(b, {}, SimpleNamespace(is_set=lambda: False))
    b.client = SimpleNamespace(connected=True,eio=SimpleNamespace(state="connected"))
    guard.reader = SimpleNamespace(is_alive=lambda: False)
    started = []
    fake = SimpleNamespace(start=lambda:started.append(True), is_alive=lambda:True)
    with patch.object(bl.threading, "Thread", return_value=fake):
        guard.maintain(1.)
        assert guard.reader is None and guard.due > 1.
        guard.maintain(10.)
        assert not started and b.status == "Candle disconnect unconfirmed"
        b.client.connected = False
        b.client.eio.state = "disconnected"
        guard.maintain(71.)
        guard.maintain(72.)
        assert len(started) == 1 and b.client is None
