"""Offline checks for the display and its observers. No engine, credentials or tape."""
from datetime import date, datetime
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config
from apex.engine import avwap, indicators, guard, summit_net, premium_plan

DAY = "2026-12-22"


def test_history_widths_and_labels():
    assert indicators.NB == config.CONTINUOUS_MINUTES == 375
    assert avwap.NBAR == config.FO_BAR_CAPACITY == 390
    earlier = np.full(avwap.NBAR, np.nan)
    earlier[:375] = np.arange(375) + 25000.
    prior = [(d, earlier, earlier, earlier, np.zeros(avwap.NBAR)) for d in ("2026-12-18", "2026-12-21")]
    book = indicators.Book(DAY, prior, capacity=avwap.NBAR)
    book.rows[0] = dict(o=25111, h=25112, l=25110, c=25111, v=100)
    C, offset, _, _ = book.cols(78)
    assert offset == 750
    assert all(len(a) == offset+78 for a in C.values())
    assert C["c"][offset] == C["o"][offset] == 25111
    assert list(C["tb"][offset:]) == list(range(78))
    earlier[382] = 25001
    assert book.cols(1)[1] == 766


def test_guard_preserves_real_gap_and_seconds():
    g = guard.DataGuard()
    t = datetime(2026,12,22,9,15,tzinfo=config.IST).timestamp()
    g.gaps.extend([(t, t+21, "feed stale: futures quote 401 s old"),
                   (t+60, t+84, "engine paused 6 s")])
    info = g.view(t+90)
    assert info["gaps_today"] == 2 and info["outages_today"] == 1
    assert info["opening_pause_s"] == 21 and info["gap_s_today"] == 45
    g.gaps[0] = (t, t+21, "feed not live")
    assert g.view(t+90)["outages_today"] == 2


def test_cost_labels_remain_separate():
    a = dict(entry=100.,exit=110.,qty=65,depth_net_estimate=544.)
    b = dict(entry=100.,exit=90.,qty=65,depth_net_estimate=None,
             depth_buy=100.,exit_trigger_t=11.,t_in=6.,t_out=12.,key="X")
    book = SimpleNamespace(day=DAY,trades=[a,b],capital=100000.)
    r = summit_net.dashboard_totals(book)
    assert r["paper_count"] == 2 and r["paper_net"] < 0
    assert r["depth_count"] == 1 and r["depth_subtotal"] == 544.
    assert r["pending"]["key"] == "X"
    assert summit_net.balance(book.trades) is None
    assert "funded" not in b and b["depth_net_estimate"] is None


def test_exact_greek_row_only():
    ctx = dict(entry_greeks={7:dict(vega=4.)},weather=dict(vega=123.))
    opt = dict(id=7,bid=99.,ask=100.,delta=.5,gamma=.003,theta_min=-.025)
    plan = premium_plan.premium_plan(ctx,opt)
    assert "vega" not in plan["missing"]
    assert plan["required_underlying_points"]["20"]["0.0"] == pytest.approx(
        premium_plan.required_move(100,99,.5,.003,-.025*375/1440,4,20))
    assert "vega" in premium_plan.premium_plan(ctx,dict(opt,id=8))["missing"]


def test_cash_candle_generation_and_weighted_average():
    from apex.breadth_live import Basket
    b = Basket(DAY,{"EXAMPLE":(100.,"Example")},{},{"A":"EXAMPLE"})
    gen = b.reset("Connecting")
    t = datetime(2026,12,22,10,tzinfo=config.IST).timestamp()
    for i,p,v in ((0,100,5),(1,110,15)):
        msg=f"NSE,A,98,120,100,{p},{v},{DAY} 10:00:0{i},1SEC"
        assert b.receive(msg,gen,t+i+.2)
        assert not b.receive(msg,gen,t+i+.3)
    assert b.snapshot(t+2)["av"]["EXAMPLE"] == [t,107.5,20.]
    b.reset("Lost connection")
    after = b.snapshot(t+3)
    assert not after["av"] and after["stocks"][0][-1] is None
    assert after["last_seen"]["EXAMPLE"] == t+1


def test_market_context_excludes_torn_or_inconsistent_books():
    from apex.table import ROW_DTYPE
    from apex.dashboard_anchors import Anchors
    a=Anchors.__new__(Anchors)
    a.open,a.month=1000.,DAY
    a.items=[dict(id=0,key=f"NIFTY|OPT|{DAY}|25000|CE",rr="CE",strike=25000,kind="opt",expiry=DAY)]
    rows=np.zeros(1,dtype=ROW_DTYPE)
    r=rows[0]
    r["ltp"],r["ltt"],r["oi"]=101.,1019.,650
    r["oi_recv_ns"]=1019000000000
    r["recv_ns"]=r["depth_ns"]=int(1019.5*1e9)
    r["ask"],r["bid"],r["bqty"],r["aqty"],r["ttq"]=102.,100.,100,75,555
    for side,p in (("b",100),("a",102)):
        r[side+"px"][0]=p
        r[side+"q"][0]=150
        r[side+"o"][0]=4
    seen=a.market_context(rows,[True],1020.,DAY)
    assert seen["depth"]["25000|CE"]["bids"][0] == [100.,100,4]
    assert seen["depth"]["25000|CE"]["rowId"] == 0
    assert seen["terms"][DAY]["25000|CE"][:2] == [100.,102.]
    assert seen["oi"][DAY]["25000|CE"] == [650,1019.]
    assert not a.market_context(rows,[False],1020.,DAY)["depth"]
    r["bid"]=99
    assert not a.market_context(rows,[True],1020.,DAY)["depth"]


@pytest.mark.parametrize("backlog,allow",[(0,True),(1,False)])
def test_dashboard_depth_only_missing_existing_rows(backlog,allow):
    from apex.feed_breeze import BreezeFeed
    feed=BreezeFeed.__new__(BreezeFeed)
    feed.w0=date.fromisoformat(DAY)
    feed.t=SimpleNamespace(c=lambda k:{"rec_state":1,"rec_backlog":backlog}.get(k,0))
    feed.subscribed=set()
    feed.reg=SimpleNamespace(items=[],by_key={},by_token={"fo":{}})
    for rr,sign in (("CE",-1),("PE",1)):
        for j in (-1,0,1,2):
            i=len(feed.reg.items)
            feed.reg.by_key[f"NIFTY|OPT|{DAY}|{25000+sign*j*50}|{rr}"]=i
            feed.reg.by_token["fo"][str(i)]=i
            feed.reg.items.append(dict(token=f"4.1!{i}",depth_token=f"4.2!{i}" if i!=3 else None))
    calls=[]
    feed.token=lambda *a:("4.1!3","4.2!3")
    feed.breeze=SimpleNamespace(subscribe_feeds=lambda stock_token:calls.append(stock_token) or {"Success":True})
    feed.follow_dashboard_depth(25000)
    feed.follow_dashboard_depth(25000)
    assert calls == ([["4.2!3"]] if allow else [])
    assert feed.reg.items[3]["depth_token"] is None


def test_invalid_learning_snapshot_keeps_both_files(tmp_path):
    from apex.forecast_lab import core,live
    lab=core.Lab(options=False)
    primary,backup=str(tmp_path/"state.json"),str(tmp_path/"previous.json")
    assert live.save_state(lab,primary,backup)
    assert live.save_state(lab,primary,backup)
    copies={p:p.read_bytes() for p in tmp_path.iterdir()}
    lab.kappa[0]=np.nan
    assert not live.save_state(lab,primary,backup)
    assert all(p.read_bytes()==old for p,old in copies.items())
