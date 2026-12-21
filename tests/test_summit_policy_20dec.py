"""Causality, independent exit state, fresh pressure and account-level defaults."""
import math
import pickle
import statistics
from types import SimpleNamespace as Box

import numpy as np
import pytest

from apex import config
from apex.engine import conductor, paper, summit
from apex.engine.summit_policy import ManagedSummit, Peers, SpotClock, liquid, plan_for, supports
from apex.engine.council.summit_turn import Strategy


def test_pooled_variance_is_independent_of_poll_delay_and_survives_restart():
    a, b = SpotClock(), SpotClock()
    path = [25000 + 12*math.sin(i/8) for i in range(2030)]
    for i, px in enumerate(path):
        now = 20000+i
        # Quotes came before each boundary. Both schedules see the same quote by its close.
        a.observe(now, now-.2, px)
        b.observe(now+.06*(i%5), now-.2, px)
        if i==450:
            b=pickle.loads(pickle.dumps(b))
    expected=statistics.mean((path[j]-path[j-60])**2 for j in range(len(path)-1741,len(path)))
    assert a.value()==b.value()==round(expected,3)
    assert a.count==1741
    b.observe(now+.5,now+.4,100.)
    assert b.value()==a.value()  # no revision of a closed second


def test_clock_does_not_backfill_a_gap_with_a_later_price():
    c=SpotClock()
    for t in range(1000,1350):
        c.observe(t,t,200+t)
    assert c.value()==3600
    c.observe(1351.5,1351.3,9999)
    assert c.samples[-1]==1549
    c.observe(1550,1550,3000)
    assert c.value() is None
    c.observe(4500,4500,3000)
    assert c.count==0


@pytest.mark.parametrize("source", [summit.PULL,summit.FILL])
def test_setup_not_source_chooses_plan(source):
    p=dict(src=source,pb={"d":1},ep_type="SPOT-PULLBACK",expiry="2026-12-22",plan_day="2026-12-18")
    assert plan_for(p)=="premium"
    assert plan_for(dict(p,plan_day=p['expiry']))=="structure"
    assert plan_for(dict(p,ep_type="RETEST"))=="source"
    assert plan_for(dict(p,src=summit.BRK))=="source"


def managed(features):
    order=list(config.VARIANTS)+["edge_clock","summit_turn"]
    return ManagedSummit("2026-12-18",order,"trial_"+features,features,log_dir=None)


def test_managed_follow_works_even_when_the_source_has_closed(monkeypatch):
    sc=managed("plan")
    p=dict(exit_plan="premium",src=summit.FILL)
    original={}
    cb=Box(pos=p,p=original)
    seen=[]
    monkeypatch.setattr(paper,"check_exit", lambda book,ctx:seen.append(book.p["max_hold_s"]))
    assert sc._follow(cb,{}, {}) is None
    assert cb.p is original and seen==[1800]
    def broken(book,ctx):
        raise RuntimeError("data error")
    monkeypatch.setattr(paper,"check_exit",broken)
    with pytest.raises(RuntimeError):
        sc._follow(cb,{}, {})
    assert cb.p is original


def test_live_default_and_clock_alias_do_not_mutate_other_accounts(monkeypatch):
    monkeypatch.setattr(config,"SUMMIT_FEATURES","")
    assert type(conductor.live_conductor("2026-12-18",list(config.VARIANTS),log_dir=None)) is conductor.AdaptiveConductor
    sc=managed("clock")
    books={summit.PULL:1,"edge_clock":2}
    monkeypatch.setattr(conductor.AdaptiveConductor,"step",lambda self,cb,b,c:b[summit.PULL])
    assert sc.step(None,books,{})==2
    assert books[summit.PULL]==1


def test_peer_coverage_and_staleness():
    e=Box(key={"BANKNIFTY|FUT":0,"FINNIFTY|SPOT":1},domino=Box(eq_ids=[2,3],eq_w=[.6,.4]))
    m=Peers()
    def tick(t,v,age):
        return m.update(e,{"recv_ns":[(t-z)*1e9 for z in age],"bid":[v-1],"ask":[v+1],"ltp":[0,v,v,v]},t)
    assert not tick(100,100,[0]*4)
    r=tick(160,99,[0,6,0,0])
    assert r["fin"] is None and supports(r,-1) and not supports(r,1)
    r=tick(220,95,[0,0,0,9])
    assert r["basket"] is None and r["fin"] is None and not supports(r,-1)
    assert not supports({},-1)


def test_reversal_requires_both_premium_spreads_and_futures():
    d=Box(col={(100,"PE"):0,(100,"CE"):1},age=np.zeros((16,2)),bid=np.ones((16,2))*10,
          ask=np.ones((16,2))*11,fut=np.arange(16)[::-1],fwd_fresh=[True]*16)
    d.bid[-1,0],d.ask[-1,0]=12,13
    d.bid[-1,1],d.ask[-1,1]=8,9
    assert Strategy.confirmed(d,15,100,"PE",1)
    d.age[0,1]=3
    assert not Strategy.confirmed(d,15,100,"PE",1)
    d.age[0,1]=0
    d.ask[-1,1]=10
    assert not Strategy.confirmed(d,15,100,"PE",1)


def test_pressure_waits_for_new_quote_and_full_quantity(monkeypatch):
    sc=managed("pressure")
    monkeypatch.setattr(sc,"_log",lambda *a,**k:None)
    monkeypatch.setattr(sc,"_record",lambda cb,ctx,t:t)
    monkeypatch.setattr(paper,"close_trade",lambda cb,ctx,px,reason,o:reason)
    p=dict(rr="CE",dir=1,entry_ask=100.,entry=100.,key="held",qty=650,t_in=80)
    cb=Box(pos=p)
    opt=dict(id=0,age=.5,bid=95.,ask=96.)
    books={"summit_turn":Box(pos=dict(t_in=100,rr="PE",key="opposite"))}
    snap=dict(bqty=[650],depth_ns=[101e9],bpx=np.array([[95.]]),bq=np.array([[650]]))
    ctx=dict(now_s=100,by_key={"held":opt},_m=Box(snap=snap),summit_peers={"bank":-.1,"fin":-.1})
    assert sc._own_exit(cb,books,ctx,summit.ORB) is None
    assert p["pressure_at"]==100
    ctx["now_s"]=101.1
    assert sc._own_exit(cb,books,ctx,summit.ORB) is None
    ctx["now_s"]=101.6
    assert sc._own_exit(cb,books,ctx,summit.ORB)=="SUMMIT opposing pressure"
    snap.update(bqty=[65],depth_ns=[101e9],bpx=np.array([[95.,94.5]]),bq=np.array([[65,585]]))
    assert liquid(ctx,opt,650)
    assert not liquid(ctx,opt,715)
    snap["depth_ns"]=[90e9]
    assert not liquid(ctx,opt,650)


@pytest.mark.parametrize("bid,age,peers,blackout",[(101.,0,2,False),(95.,6,2,False),(95.,0,1,False),(95.,0,2,True)])
def test_pressure_does_not_arm_without_evidence(bid,age,peers,blackout,monkeypatch):
    sc=managed("pressure")
    monkeypatch.setattr(sc,"_log",lambda *a,**k:None)
    p=dict(rr="CE",dir=1,entry_ask=100.,entry=100.,key="held",qty=650,t_in=80)
    ctx=dict(now_s=100,by_key={"held":dict(bid=bid,ask=bid+1,age=age)},blackout={"on":blackout},
             summit_peers={"fin":-.1,"bank":-.1 if peers==2 else .1})
    sc._own_exit(Box(pos=p),{"summit_turn":Box(pos=dict(t_in=100,rr="PE",key="opposite"))},ctx,summit.ORB)
    assert "pressure_at" not in p


def test_auxiliary_holdings_never_feed_reference_forecast(monkeypatch):
    from apex.engine_main import Engine
    from datetime import datetime
    observations=[]
    def observed(*a,**kw):
        observations.extend(kw["extra"])
    monkeypatch.setattr(paper,"choose_contract",lambda *args:(None,""))
    def holding(k):
        return Box(pos={"rr":"CE","strike":k,"expiry":"2026-12-22"},p={})
    e=Box(fut_id=0,domino=Box(eq_ids=np.array([1]),eq_w=np.array([1.]),eq_sym=["X"]),
          w0="2026-12-22",day="2026-12-18",_gap_on=False,now_dt=datetime(2026,12,18,10,15),
          key={},_pred_grid=None,pred=Box(update=observed),PRED_HELD_CAP=4,champion="conductor",
          books={"conductor":holding(25200),"p05_adaptive":holding(25300),"spot_pb45":holding(25400),
                 "edge_clock":holding(24800),"trial_clock_plan_pressure":holding(24900),
                 "summit_turn":holding(25000)})
    snap={k:np.array([25100.,25100.]) for k in ("bid","ask","ltp","bq","aq","ttq","recv_ns","depth_ns")}
    Engine._pred_feed(e,101,snap,{"options":[]})
    assert observations==[(25200.,0,"held"),(25300.,0,"held"),(25400.,0,"held")]
