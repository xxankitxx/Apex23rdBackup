from types import SimpleNamespace as Box
from copy import deepcopy
import json
import math

import pytest

from apex import config
from apex.engine import summit_entry as model, conductor, summit
from apex.engine.summit_policy import ManagedSummit

NOW = 1800000000
CALL = "NIFTY|OPT|2026-12-22|25000|CE"
PUT = CALL[:-2]+"PE"


def market(direction=1, periods=12):
    key, other = (CALL, PUT) if direction==1 else (PUT, CALL)
    o = dict(key=key, id=1, bid=100., ask=100.1, age=.2, iv=15., delta=direction*.6,
             rr=key[-2:], gamma=.001, theta_min=-.04)
    opposite = dict(o, id=2, key=other, rr=other[-2:], delta=-direction*.4)
    snap = dict(bid=[25000.-.1], ask=[25000.+.1], depth_ns=[0,(NOW-.5)*10**9],
                apx=[[],[100.1,100.2]], aq=[[],[130,1000]],
                bpx=[[],[100.,99.9]], bq=[[],[130,1000]])
    tape = model.EntryTape()
    ctx = dict(now_s=NOW, entry_snap=snap, entry_fid=0, fut_age=.1,
               by_key={key:o, other:opposite}, options=[o,opposite],
               entry_tape=tape, entry_greeks={1:dict(vega=4.)},
               summit_peers=dict(bank=-direction*.001, fin=-direction*.002, basket=0., coverage=.8))
    # Include a full minute before even the oldest path for direction matching.
    for sec in range(NOW-180*periods-120, NOW, 15):
        ctx["now_s"]=sec
        tape.update(ctx,snap,0)
    tape.frames[NOW-15]=model.Frame(NOW-15,25000.+direction*4,
        {key:(102.,102.1,15.),other:(98.,98.1,15.)})
    ctx["now_s"]=NOW
    return ctx,key,other


def read(ctx,key):
    return model.decision(ctx,key,100000)


@pytest.mark.parametrize("sign",[1,-1])
def test_reversal_requires_three_independent_conditions_and_is_symmetric(sign):
    ctx,key,mate = market(sign)
    z=read(ctx,key)
    assert z["veto"] and z["reversal"] and z["weak"] and z["against"]==2
    assert z["paths"]==12 and z["reached"]==z["cleared"]==0
    assert z["units"]==975
    assert 0<z["break_even_points"]<z["target_points"]
    assert z["buy"]>100.1 and z["sell"]<100.
    ctx["summit_peers"]["fin"]=0.
    assert not read(ctx,key)["veto"]
    ctx["summit_peers"]["fin"]=-sign*.002
    ctx["by_key"][mate]["bid"]=97.9
    assert not read(ctx,key)["veto"]


def test_unresponsive_bid_and_protected_convex_move():
    c,k,m=market()
    c["entry_tape"].frames[NOW-15]=model.Frame(NOW-15,24990.,
        {k:(100.,100.1,16.),m:(100.,100.1,15.)})
    assert read(c,k)["absorbed"] and read(c,k)["veto"]
    c["entry_tape"].frames[NOW-15]=model.Frame(NOW-15,24990.,
        {k:(99.,99.1,16.),m:(100.,100.1,15.)})
    assert read(c,k)["protected"] and not read(c,k)["veto"]
    c["entry_tape"].frames[NOW-15]=model.Frame(NOW-15,24990.,
        {k:(100.,100.1,16.),m:(101.,101.1,15.)})
    assert read(c,k)["protected"] and not read(c,k)["veto"]


def test_credible_path_or_strong_60_second_bid_overrides_short_reversal():
    c,k,m=market()
    tape=c["entry_tape"]
    for j in range(12):
        sec=NOW-60-180*j-90
        tape.frames[sec]=model.Frame(sec,25010.,tape.frames[sec].quotes)
    x=read(c,k)
    assert x["reached"]==12 and not x["veto"]
    c,k,m=market()
    c["entry_tape"].frames[NOW-60].quotes[k]=(95.,95.1,15.)
    assert read(c,k)["protected"] and not read(c,k)["veto"]


@pytest.mark.parametrize("issue",["stale", "bad_depth","small_depth","crossed","future_depth",
                                "missing_greek","untrusted_fut","basket","gap","startup","missing_leg","blackout"])
def test_missing_evidence_cannot_reject(issue):
    c,k,m=market(periods=5 if issue=="startup" else 10)
    if issue=="stale": c["by_key"][k]["age"]=5.01
    if issue=="bad_depth": c["entry_snap"]["bpx"][1][1]=101.
    if issue=="small_depth": c["entry_snap"]["aq"][1][1]=400
    if issue=="crossed": c["by_key"][k]["ask"]=99.
    if issue=="future_depth": c["entry_snap"]["depth_ns"][1]=(NOW+1)*10**9
    if issue=="missing_greek": c["entry_greeks"][1]["vega"]=math.nan
    if issue=="untrusted_fut": c["fut_age"]=7
    if issue=="basket": c["summit_peers"].update(bank=None,coverage=.69)
    if issue=="gap": del c["entry_tape"].frames[NOW-15]
    if issue=="missing_leg": del c["by_key"][m]
    if issue=="blackout": c["blackout"]={"on":True}
    result=read(c,k)
    assert result["action"]=="fallback" and not result["veto"]


def test_future_labels_and_future_packets_do_not_change_the_decision():
    c,k,m=market()
    old=read(c,k)
    c["by_key"][k].update(peak_pts=500,ret_pct=50,reason="TARGET",pnl_rs=30000,exit=150)
    c["entry_tape"].frames[NOW+15]=model.Frame(NOW+15,27100.,{})
    assert read(c,k)==old
    assert json.loads(json.dumps(old,allow_nan=False))==old
    c["entry_tape"].frames[NOW-90]=model.Frame(NOW-90,25000.,{})
    assert read(c,k)["paths"]==old["paths"]-1


def test_fee_units_gamma_and_adverse_barrier_order():
    assert model.required_points(2,-.5,0)==4
    x=model.required_points(3,.55,.002)
    assert .55*x+.001*x*x==pytest.approx(3)
    assert model.fees(3575,100000,False)==pytest.approx((60+35.63)*1.18+150)
    paths=[[(-12.,0.,.25),(20.,0.,3.)],[(0.,1.,.25),(-12.,0.,3.)]]
    r=model.scenario_stats(paths,.5,.0001,-.05,4.,.5,100.)
    assert r["reached"]==r["cleared"]==1
    assert r["reach_rate"]==.5


def test_markouts_use_original_quantity_and_only_prices_observable_when_due():
    c,k,m=market()
    x=read(c,k)
    assert model.markout(c,k,x,NOW+60).get("issue")
    c["now_s"]+=60
    c["entry_snap"]["depth_ns"][1]=c["now_s"]*10**9
    review=model.markout(c,k,x,NOW+60)
    assert review["units"]==975 and review["net"]==pytest.approx(-975*x["friction"])
    assert model.markout(c,k,x,NOW+58).get("issue")
    assert x["action"]=="decline"


def policy(name="entry"):
    return ManagedSummit("2026-12-18",list(config.VARIANTS)+["summit_turn"],"trial_"+name,name,log_dir=None)


def test_upstream_veto_wins_and_pending_signal_never_reprices(monkeypatch):
    sc=policy()
    c,k,_=market()
    m=dict(book=summit.LEAD)
    pe=dict(key=k,t=NOW)
    cb=Box(capital=100000)
    monkeypatch.setattr(conductor.Conductor,"_check",lambda *args: "original rule")
    assert sc._check(m,pe,cb,{},c,None)=="original rule"
    sc=policy()
    monkeypatch.setattr(conductor.Conductor,"_check",lambda *args: None)
    assert "Summit entry" in sc._check(m,pe,cb,{},c,None)
    c["now_s"]+=2
    c["summit_peers"].update(bank=1.,fin=1.)
    assert "Summit entry" in sc._check(m,pe,cb,{},c,None)
    assert policy()._check(m,pe,cb,{},c,None) is None


def test_account_priority_and_maximum_lots_survive_declined_first_choice(monkeypatch):
    sc=policy()
    c,k,m=market()
    c.update(now_dt=None,risk_only=False)
    cb=Box(ctl={},pos=None,capital=100000,trades=[])
    books={b:Box(ctl={},pos=None) for b in summit.BOOKS}
    first,second=[s["book"] for s in sc.members[:2]]
    for book,key in ((first,k),(second,m)):
        books[book].ctl["pending_entry"]=dict(t=NOW,key=key)
    monkeypatch.setattr(conductor.Conductor,"_check",lambda *args: None)
    # The second option lacks valid depth. Its standard upstream eligibility remains in force.
    c["entry_greeks"][2]=dict(vega=None)
    assert sc.step(cb,books,c)[0]=="owner"
    assert cb.ctl["owner"]["book"]==second and not cb.pos
    books[first].ctl.clear()
    books[second].ctl.clear()
    c["now_s"]+=.5
    books[second].pos=dict(trigger_t=NOW,t_in=NOW+.5,key=m,entry=100.,time_in="10:00:00",
                           rr="PE",dir=-1,qty=65,why="example")
    orig=deepcopy(books[second].pos)
    assert sc.step(cb,books,c)[0]=="entry"
    assert cb.pos["qty"]==975 and cb.pos["entry_model"]["action"]=="fallback"
    assert books[second].pos==orig
    assert sc._entry_notes[first,k,NOW]["veto"]


def test_other_feature_sets_do_not_install_the_entry_filter():
    assert not hasattr(policy("plan_pressure"),"_entry_notes")
    assert policy("entry_plan_pressure").features=={"entry","plan","pressure"}


def test_four_accounts_see_same_trigger_in_synthetic_engine(monkeypatch):
    from tests.test_summit_engine_16dec import _rig, EXP
    from apex.engine import paper
    monkeypatch.setattr(config,"SUMMIT_COMPARISON",True)
    monkeypatch.setattr(config,"SUMMIT_ENTRY_ENABLED",True)
    monkeypatch.setitem(config.VARIANTS,"summit_turn",dict(config.VARIANTS["rev_fbreak"],council="summit_turn"))
    names=("trial_entry","trial_plan_pressure","trial_entry_plan_pressure")
    for k in names:
        monkeypatch.setitem(config.VARIANTS,k,dict(config.VARIANTS["conductor_s17"],shadow_policy="summit"))
    rig=_rig("entry151",monkeypatch,"2026-12-21")
    try:
        rig.warm(25240.)
        eng=rig.eng
        assert type(eng.conductor) is conductor.AdaptiveConductor
        key=f"NIFTY|OPT|{EXP}|25200|CE"
        ctx=eng.ctx
        assert ctx["entry_tape"] is eng.summit_entry and eng.summit_entry.frames
        assert key in eng.summit_entry.frames[max(eng.summit_entry.frames)].quotes
        assert ctx["entry_greeks"][ctx["by_key"][key]["id"]]["vega"]>0
        paper.request_entry(eng.books[summit.BRK],ctx,ctx["by_key"][key],"SPOT brk")
        eng._conductor_step(ctx)
        for k in names:
            sc=eng.shadow_conductors[k]
            sc.step(eng.books[k],eng.books,ctx)
            assert eng.books[k].ctl["owner"]["book"]==summit.BRK
            if "entry" in k:
                z=sc._entry_notes[summit.BRK,key,ctx["now_s"]]
                assert z["action"]=="fallback" and not z["veto"]
        assert eng.books["conductor"].ctl["owner"]["book"]==summit.BRK
        rig.step(25241.,5)
        assert not getattr(eng,"faults",None)
    finally:
        rig.close()
