"""Boundaries of the after-close reports. Temporary files only."""
from datetime import datetime
import json
import pytest
from apex import gateway
from apex.conductor import evolution as ev, evolution_round as er, evolution_observations as eo, ideas


def test_no_interim_peer_amounts_or_clone_inference():
    raw=dict(round=dict(name="Round",done=2,over=False,rows=[dict(account='conductor_fd',days=2,net_rs=91991)]),
             cases=[dict(kind='Loss',peer_detail='91991',impact_rs=-100),dict(kind='Other account',peer_sensitive=True,impact_rs=91991)],
             shadow=[dict(name='conductor_fd',original_rs=91991,note='91991',delta_rs=91991),
                     dict(name='original',original_rs=91991,note='91991',status='Better',same_as='conductor_fd',delta_rs=123)],
             weekly=['Live','Coverage','Peer 91991'],metrics=[dict(label='Refusal',round_sensitive=True,value='91991')],
             highlights=['Shadow 24 · 91991','While the account was flat, 91991'])
    masked = ev._dashboard(raw)
    assert "91991" not in json.dumps(masked) and "same_as" not in json.dumps(masked)
    assert masked["shadow"][0]["status"]=="Sealed" and masked["shadow"][1]["delta_rs"]==123
    assert masked["cases"]==[dict(kind="Loss",impact_rs=-100)]
    raw["round"]["over"]=True
    assert ev._dashboard(raw)["shadow"][0]["original_rs"]==91991


def test_missing_flagged_day_restores_exactly_and_does_not_launder(tmp_path,monkeypatch):
    day="2026-12-29"
    def fake(*a,**kw):
        return dict(schema=1,day=day,issues=["Missing at open"],accounts={},live=dict(valid=False)),{},{}
    monkeypatch.setattr(ev,"_daily",fake)
    ev.publish(tmp_path,{"day":day})
    base=er.folder(tmp_path)
    path=base/"days"/(day+".json")
    original=path.read_bytes()
    path.unlink()
    monkeypatch.setattr(ev,"_daily",lambda *a,**k:pytest.fail("should restore the previous seal"))
    ev.publish(tmp_path,{"day":day})
    assert original==path.read_bytes() and ev._summary(base,day)["issues"]==["Missing at open"]
    monkeypatch.setattr(ev,"_review_version",lambda: "changed")
    with pytest.raises(ValueError,match="different version"):
        ev.publish(tmp_path,{"day":day})
    path.unlink()
    report=base/"reviews"/(day+".json")
    record=er.read(report)
    record["sealed_session"]["issues"]=[]
    er.write(report,record)
    with pytest.raises(ValueError,match="Damaged"):
        ev.publish(tmp_path,{"day":day})
    assert not path.exists()


def test_two_round_semantics_survive_explanatory_field_only(tmp_path):
    spec,ds=er.window("2027-02-01")  # first full 20-session comparison after Doc 252
    base=er.folder(tmp_path)
    rows={}
    for d in ds:
        def row(net):
            return dict(valid=True,trades=1,touch_legs=0,full_depth_trades=1,net_rs=net)
        r=rows[d]=dict(day=d,schema=1,mark="same",issues=[],review_policy_id=er.review_policy_id(),
                       accounts={"conductor":row(100),"conductor_pp":row(5100)})
        er.write(base/"days"/(d+".json"),dict(r,digest=er._digest(r)))
    prior=er.assess(spec,ds,rows)
    path=base/"closed"/(ds[-1]+".json")
    prior["rows"][0]["tooltip"]="Explanation added later"
    er.write(path,prior)
    spec2,ds2=er.window("2027-03-01")
    next_round=er.assess(spec2,ds2,{d:dict(row,day=d) for d,row in zip(ds2,rows.values())})
    ev._confirm(base,spec2,next_round)
    assert next_round["confirmed"]==["conductor_pp"]
    prior["rows"][0]["ahead_rs"]+=1
    er.write(path,prior)
    ev._confirm(base,spec2,next_round)
    assert not next_round["confirmed"]


def test_observer_rank_must_not_inherit_nearby_quote(tmp_path):
    d="2026-12-29"
    t=datetime.fromisoformat(d+"T09:16:00+05:30").timestamp()
    p=dict(at=t,value=50,points=3.75,quality=.5,spot=25001,fut=25023)
    h=dict(day=d,v=3,mode="live",last=t+22000,support=[p],resistance=[],supportPoints=[p],resistancePoints=[])
    path=tmp_path/"current.json"
    er.write(path,dict(day=d,at=h["last"],srHistory=h))
    nearby=dict(p,at=t+.01,score=50,bid_change_pct={"5m":20})
    data=dict(high=dict(raw=[nearby],weighted=[nearby]),low=dict(raw=[],weighted=[]))
    got=eo._final_ranks(path,d,data)["high"]["weighted"][0]
    assert got["spot"]==25001 and got["fut"]==25023 and "bid_change_pct" not in got
    assert eo._final_ranks(path,"2026-12-30",data) is None
    p["points"]=14
    er.write(path,dict(day=d,at=h["last"],srHistory=h))
    with pytest.raises(ValueError):
        eo._final_ranks(path,d,data)


def test_single_metric_health_and_no_polluted_baseline():
    recent=[dict(health={"slow_pct":.22}) for _ in range(3)]
    incident=dict(health={"slow_pct":1.2},health_alerts=["slow_pct"])
    metrics,notes=ev._health(recent+[incident]*5)
    assert metrics[0]["alert"] and "0.22" in metrics[0]["note"] and notes
    assert ev._health([dict(health={"looks_s":8.30})])[1]
    assert not ev._health(recent)[1]


def test_strip_and_logging(tmp_path,monkeypatch):
    monkeypatch.setattr(gateway.config,"LOG_DIR",str(tmp_path))
    monkeypatch.setattr(gateway,"_LOGGED",{})
    for m in ("one","two"):
        gateway._log("evidence-stall",m)
    assert (tmp_path/"gateway.log").read_text().count("evidence-stall")==2
    er.write(tmp_path/"scorecard_2026-12-28.json",dict(day="2026-12-28",today=[dict(account=ev.LIVE,net_rs=123)],
             round=dict(name="R",over=True,passed=["conductor_fd"],rows=[dict(account="conductor_fd",guard_notes=["x"])])))
    r=gateway.record_summary(str(tmp_path))["round"]
    assert r["flagged"] and not r["passed"] and not r["confirmed"]
    er.write(tmp_path/"scorecard_2026-12-29.json",dict(day="2026-12-29",interim=True))
    assert gateway.record_summary(str(tmp_path))["previous"]==dict(day="2026-12-28",net_rs=123)


def test_deterioration_requires_matching_build_and_observations():
    reviews=[dict(mark="a",live=dict(valid=True,net_rs=100 if i<5 else -10),cases=[dict(kind="Loss")]) for i in range(10)]
    assert len(ideas.diagnostics(reviews))==2
    reviews[-1]["mark"]="b"
    assert not ideas.diagnostics(reviews)


def test_supervisor_and_review_process_see_same_effective_rules(tmp_path,monkeypatch):
    import os
    import run_apex
    env = dict(os.environ)
    run_apex.live_policy_defaults(env)
    monkeypatch.setattr(os,"environ",env)
    assert run_apex._stamp_live_policy(str(tmp_path),datetime(2026,12,29,8,45))
    monkeypatch.setattr(os,"environ",run_apex.child_env("live",str(tmp_path)))
    spec,days=er.window("2026-12-29")
    mark,issues=er.verify_open(tmp_path,spec,days[-1])
    assert mark and not issues,issues
