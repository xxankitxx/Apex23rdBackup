"""Generated packets and dated review summaries only. No market data."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import pytest

from apex.conductor import evolution_learning as lab, evolution_model257 as model
from tests.test_challenge254 import dates, blocks
from tests.test_learning254 import helper, group, DAY, row


@pytest.fixture(scope="module")
def book():
    return helper["fixture"]("--lead")


@pytest.fixture(scope="module")
def earlier():
    sample = json.loads(subprocess.check_output(["node",str(Path(__file__).with_name("accounts254.cjs")),"--json"]))
    return [dict(automation254=dict(day=r["day"],accounts=r,plan=lab.EMPTY)) for r in blocks(sample,19)]


def test_missing_twentieth_closes_and_never_invents_evidence(tmp_path, earlier):
    day=dates(20)[-1]
    snapshot=dict(day=day)
    view=lab.close(tmp_path,snapshot,[],[*earlier,snapshot])
    a=view["accounts"]
    assert a["released"] and not a["counted"] and a["clean"]==19 and a["nomination"]=="D"
    assert snapshot["automation254"]["accounts"]["today"]["values"]=={}
    assert not view["learning"]["eligible"]
    other=dict(day=dates(21)[-1])
    new=lab.close(tmp_path,other,[],[*earlier,snapshot,other])
    assert new["accounts"]["testing"]=="D" and new["accounts"]["days"]==1
    assert not new.get("recovered")


def test_missing_entire_review_recovered_once_no_backdated_nomination(tmp_path, earlier):
    now=dict(day=dates(21)[-1])
    a=lab.close(tmp_path,now,[],[*earlier,now])
    prev=now["automation254"]["recovered"]
    assert a["recovered"]["clean"]==19 and prev["retrospective"]=="D"
    assert prev["nomination"] is None and a["accounts"]["testing"] is None
    later=dict(day=dates(22)[-1])
    assert not lab.close(tmp_path,later,[],[*earlier,now,later]).get("recovered")


def test_corrupt_last_day_is_a_missing_date(tmp_path,earlier):
    now=dict(day=dates(20)[-1])
    p=tmp_path/"evidence"/("evolution-"+now["day"]+".jsonl")
    p.parent.mkdir()
    p.write_bytes(b'{"day":')
    a=lab.close(tmp_path,now,[],[*earlier,now])
    assert a["accounts"]["released"] and a["accounts"]["clean"]==19
    assert "failed verification" in a["blockers"][0]


def test_local_gap_and_rejected_source_do_not_void_prior_receipts(tmp_path,book):
    pack=deepcopy(book)
    end=pack["rows"][-1]
    end["breaks"]=end["accounts"]["gaps"]=1
    end["coverage"].update(capacity=1,missingBook=2,failures=1)
    gap=dict(end,kind="break",previous=end["at"]-15,at=end["at"]-10)
    end["seq"]+=1
    pack["rows"].insert(-1,gap)
    public,record=helper["project"](tmp_path,pack)
    a=public["automation"]
    assert a["accounts"]["counted"] and a["accounts"]["interruptions"]==1
    assert a["learning"]["priced"]==1 and len(a["blockers"])>=3
    observed=record["automation254"]["observations"][0]
    assert observed["official"]==pack["lead"][0]["net_rs"]
    assert observed["officialRunner"] and observed["marks"]==36
    assert all("%" not in m["value"] for m in a["learning"]["forecasts"])
    gap["previous"]=gap["at"]+10
    assert not helper["project"](tmp_path,pack)[1]["automation254"]["clean"]


def test_horizons_repriced_and_isolated(tmp_path,book):
    pack=deepcopy(book)
    buy=row(pack,"funded")
    path=row(pack,"path")
    pack["rows"]=[r for r in pack["rows"] if r["kind"]!="horizon"]
    for k in (60,120,360):
        due=buy["fill"]+5*k
        m=dict(path["marks"][-1],t=due+1,quote=due+.9,depth=due+.9,grid=k)
        pack["rows"].insert(-1,dict(m,v=1,day=DAY,kind="horizon",at=m["t"],id=buy["id"]))
    for i,r in enumerate(pack["rows"],1):
        r["seq"]=i
    public,snap=helper["project"](tmp_path,pack)
    x=snap["automation254"]["observations"][0]
    assert x["laterRunner"] and set(x["later"])=={"300","600","1800"}
    assert x["marks"]==36 and public["automation"]["accounts"]["counted"]
    pack["rows"][-2]["net"]+=.01
    assert not helper["project"](tmp_path,pack)[1]["automation254"]["clean"]


def test_criteria_and_incomplete_marks():
    assert model.critical(5)==pytest.approx(4.60409487)
    data=group(-4,20,2)
    for s in data:
        s.update(complete=False,marks=29)
    assert lab._fit(data)["action"]=="avoid"
    for s in data:
        s["marks"]=28
    assert lab._fit(data)["action"]=="observe"
    for s in data:
        s["marks"]=35
    data[0].update(laterRunner=True)
    assert lab._fit(data)["action"]=="observe"
    data[0].update(laterRunner=False,high=25)
    interval=model.rates(data,20)
    assert interval["known"]==1 and interval["unknown"]==39 and interval["upper"]==1
    for s in data[:2]:
        s["ret"]=None
    assert lab._fit(data)["upper"]>0 and lab._fit(data)["action"]=="observe"
    for s in data[:9]:
        s["ret"]=None
    assert lab._fit(data) is None


def test_side_and_expiry_specific_parent_without_duplicate_prior():
    side=[dict(s,stratum="CE/expiry",uid=str(i)) for i,s in enumerate(group(3))]
    alias=[dict(s,f="heavy") for s in side]
    cells=lab.cells(side+alias)
    assert cells["premium"]==lab.cells(side)["premium"]
    d=dict(rr="CE",day=DAY,expiry=DAY,family="premium",regime="up")
    plan=dict(cells=cells)
    assert lab._expected(plan,d) is cells["premium/up/CE/expiry"]
    assert lab._expected(plan,dict(d,rr="PE")) is cells["premium/up"]
    assert lab._expected(plan,dict(d,regime="unknown")) is cells["premium"]
    assert cells["premium"]["mean"]<3


def test_future_only_ridge_and_deduplication():
    ds=dates(41)
    cases=[dict(day=d,uid=d+"-"+str(k),x=[k,None,2,0,None,1,5,10],ret=k-2)
           for d in ds[:40] for k in range(5)]
    assert "coefs" not in model.ridge(cases*2,ds[38])
    m=model.ridge(cases*2,ds[39])
    assert len(m["coefs"])==17 and m["n"]==200 and m["days"]==40
    current=dict(cases[0],day=ds[39],error=2)
    assert model.score(m,current) is None
    assert model.score(m,dict(current,day=ds[40]))<2
    assert model.score(m,dict(current,day=ds[40],error=None)) is None


def test_menu_pass_confirmation_rotation_and_no_auto_change():
    state={}
    assert set(lab._ORDERS)==set(lab.BOOKS)
    for order in lab._ORDERS.values():
        assert len(order)==len(lab.MENU) and set(order)==set(lab.MENU)
    source=dict(valid=True,missed=0,lost=0,runners=1,net=0,drawdown=0)
    ds=[dict(day=d,branches=dict(srPaper=dict(mode="protect",base=source,test=dict(source,net=20)))) for d in dates(8)]
    future,rows=lab._book_choices(ds,{},True,state=state,through=dates(20)[-1])
    assert state["srPaper"]["phase"]=="confirm" and future["srPaper"]=="protect"
    assert future["spot_orb45"]=="premium"
    follow=[dict(r,day=d) for r,d in zip(ds,dates(40)[20:])]
    future,rows=lab._book_choices(follow,future,True,state=state,through=dates(40)[-1])
    assert state["srPaper"]["phase"]=="review" and state["srPaper"]["first"]==dates(20)[-1]
    future,_=lab._book_choices([],future,True,state=state,through=dates(60)[-1])
    assert state["srPaper"]["phase"]=="review" and state["srPaper"]["through"]==dates(40)[-1]
    assert all("deploy" not in r for r in rows)
    assert lab._passes("structure",dict(stocks=20,structure=2))
    assert lab._passes("premium",dict(aggression=1,bid=99,ask=100))
    assert not lab._passes("anchor",dict(flow=1,confirmed=False))
    assert not lab._passes("confirm",dict(flow=1,stocks=None))


def test_wording_excluded_from_decision_seal(monkeypatch):
    original=Path.read_bytes
    identity=lab._decision_version()
    touched={}
    def edit(p):
        raw=original(p)
        if p.name=="evolution_learning.py":
            touched["label"]=1
            raw=raw.replace(b"Failed breakout",b"Reworded example").replace(b"180s net per funded",b"New label")
        return raw
    monkeypatch.setattr(Path,"read_bytes",edit)
    assert lab._decision_version()==identity and touched
    monkeypatch.setattr(lab.trial.rounds,"MIN_DIFFERENT",99)
    assert lab._decision_version()!=identity


def test_sealed_compact_worker_handoff(tmp_path):
    def launch(name,digest=None):
        base=tmp_path/name
        store=lab.cycle.folder(base)
        if digest:
            day="2026-12-22"
            plan=lab._next(day,digest,lab.EMPTY,dict(released=True,nomination=None),
                           {"apex_edge":{"action":"avoid"}},{})
            p=store/"plans"/(day+".json")
            lab.cycle.write(p,dict(day=day,automation254=dict(plan=plan)))
            lab.cycle.write(store/"latest.json",dict(day=day,planDigest=sha256(p.read_bytes()).hexdigest()))
            if name=="tampered":
                p.write_bytes(p.read_bytes()+b" ")
        else:
            base.mkdir()
        return json.loads(subprocess.check_output(["node",str(Path(__file__).with_name("handoff254.cjs")),str(base)]))
    first=launch("first")
    assert launch("clean",first["method"])["withheld"]==["C","D"]
    assert launch("tampered",first["method"])==first


def test_worker_frame_recovery():
    subprocess.run(["node",str(Path(__file__).with_name("observer257.cjs"))],check=True,timeout=15)

def test_backfilled_last_day_cannot_register_after_next_open(tmp_path,earlier):
    day=dates(20)[-1]
    old=dict(day=day,late=True)
    view=lab.close(tmp_path,old,[],[*earlier,old])
    assert view["accounts"]["released"] and view["accounts"]["nomination"] is None
    assert old["automation254"]["accounts"]["retrospective"]=="D"
    now=dict(day=dates(21)[-1])
    public=lab.close(tmp_path,now,[],[*earlier,old,now])
    assert not public["accounts"]["testing"] and public["recovered"]["day"]==day
    assert public["recovered"]["nomination"] is None
