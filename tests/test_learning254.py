"""Synthetic receipts only. No historical market input and no engine calls."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
from runpy import run_path
import subprocess

import pytest
from apex.conductor import evolution as ev, evolution_accounts, evolution_round as er
from apex.conductor import evolution_learning as lab

helper = run_path(str(Path(__file__).with_name("payload254.py")))
DAY = "2027-01-04"


@pytest.fixture(scope="module")
def generated():
    return [helper["fixture"](), helper["fixture"]("--lead")]


def row(bundle, kind):
    return next(r for r in bundle["rows"] if r["kind"] == kind)


@pytest.mark.parametrize("index", [0,1])
def test_independent_observer_audit(generated, tmp_path, index):
    public, daily = helper["project"](tmp_path, generated[index])
    record = daily["automation254"]
    assert record["clean"] and record["plan"] == lab.EMPTY
    assert all(s["complete"] and s["marks"] == 36 for s in record["observations"])
    assert all(v["valid"] for b in record["branches"].values() for v in (b["base"], b["test"]))
    amounts = record["accounts"]["today"]
    assert not amounts["faults"] and list(amounts["values"]) == ["A","A0","B","C","D"]
    assert amounts["values"]["A"]["trades"] == amounts["values"]["A0"]["trades"] == index
    assert amounts["values"]["C"]["trades"] == amounts["values"]["D"]["trades"] == 1
    obj = public["automation"]
    assert obj["learning"]["priced"] == 2-index and obj["learning"]["unknown"] == 0
    assert len(obj["opportunities"]) == 10 and len(obj["variants"]) == 34 and len(obj["regimes"]) == 5
    assert len(obj["learning"]["forecasts"]) == 25
    assert not {"today","adoptions","baseline","version"} & set(obj["accounts"])
    assert "totals" not in json.dumps(obj["accounts"])


@pytest.mark.parametrize("fault", ["seq","date","cash","method","finish","qty","buyclock","fees","ask",
                                   "sellclock","bid","net","grid","later","earlier","select","forecast","expiry"])
def test_tamper_never_learns(generated, tmp_path, fault):
    packed = deepcopy(generated[0])
    start, decision, buy, path = [row(packed,k) for k in ("start","idea","funded","path")]
    first = path["marks"][0]
    if fault=="seq": buy["seq"] += 1
    if fault=="date": decision["day"]="2027-01-05"
    if fault=="cash": start["settings"]["start"] = 50000
    if fault=="method": start["method"] = ""
    if fault=="finish": packed["rows"].pop()
    if fault=="qty": buy["qty"] -= 65
    if fault=="buyclock": buy["quoteAt"] = start["at"]
    if fault=="fees": first["fee"] += .01
    if fault=="ask": buy["asks"][0][1] = 65
    if fault=="sellclock": first["quote"] = start["at"]
    if fault=="bid": first["bids"][0][1] = 1
    if fault=="net": first["net"] += 1
    if fault=="grid": path["marks"][1]["grid"] = 1
    if fault=="later": first["offer"]["asks"][0][0] += .1
    if fault=="earlier": first["t"] = buy["at"]
    if fault=="select": next(r for r in packed["rows"] if r.get("book")=="idle")["eligible"]=False
    if fault=="forecast": decision["forecast"] = {"win":1}
    if fault=="expiry": decision["expiry"]="2027-01-01"
    view, saved = helper["project"](tmp_path, packed)
    with pytest.raises(ValueError):
        lab.read(tmp_path / "evidence" / f"evolution-{DAY}.jsonl",DAY)
    assert not saved["automation254"]["clean"] and not saved["automation254"]["observations"]
    assert not view["automation"]["accounts"]["counted"]
    assert view["automation"]["blockers"] and not view["automation"]["learning"]["eligible"]


def test_missing_marks_and_no_fabricated_outcomes(generated, tmp_path):
    bundle = deepcopy(generated[0])
    path = row(bundle, "path")
    path["marks"] = path["marks"][1:-1]
    obj, record = helper["project"](tmp_path, bundle)
    learning = obj["automation"]["learning"]
    assert (learning["eligible"],learning["unknown"],learning["priced"]) == (2,1,1)
    assert learning["forecasts"][1]["n"] == 2 and learning["forecasts"][3]["n"] == 1
    assert learning["forecasts"][12]["n"] == 1
    assert [s["cheaper"] for s in record["automation254"]["observations"]].count(None) == 1


def test_excluded_sessions_do_not_train(generated,tmp_path):
    b = deepcopy(generated[0])
    b["rows"][-1]["coverage"]["capacity"] += 1
    view, day = helper["project"](tmp_path,b)
    assert day["automation254"]["clean"] and view["automation"]["learning"]["eligible"] == 2
    assert view["automation"]["coverage"]["capacity"] == 1
    b = deepcopy(generated[0])
    b["rows"][-1]["accounts"]["partial"] = True
    view, day = helper["project"](tmp_path,b)
    assert not day["automation254"]["clean"] and view["automation"]["learning"]["eligible"] == 0


def group(value, n=15, per=2, regime="up", family="premium"):
    return [dict(day=f"2027-01-{i+1:02}",ret=value,complete=True,high=max(0,value),low=min(0,value),
                 f=family,r=regime) for i in range(n) for j in range(per)]


def test_days_not_tick_count_and_protect_runners():
    assert lab._fit(group(4,1,1000)) is None
    assert lab._fit(group(4,14,20))["action"]=="observe"
    assert lab._fit(group(4))["action"]=="prefer"
    assert lab._fit(group(-4))["action"]=="avoid"
    flat = group(-4)
    flat[0]["high"] = 20
    assert lab._fit(flat)["action"]=="observe"
    flat[0].update(complete=False, high=0,marks=35)
    assert lab._fit(flat)["action"]=="avoid"
    for item in flat[:7]: item["ret"] = None
    assert lab._fit(flat) is None


def test_regimes_pool_without_using_same_rows_twice():
    cases = group(2)+group(-3,regime="down")
    c = lab.cells(cases)
    assert c["premium"]["raw"] == -.5 and -.5<c["premium"]["mean"]<0
    # Zero dispersion gives each prior the minimum two days of strength.
    assert c["premium/up"]["mean"] == pytest.approx((15*2-2*3*15/17)/17,abs=.00001)
    assert c["premium/up"]["win"] == pytest.approx((15+2/17)/17,abs=.00001)
    assert "premium/quiet" not in c
    assert c["premium/down"]["action"] == "avoid"
    assert set(c["premium"]["rates"]) == set(map(str, lab.TARGETS))


def test_unchanged_during_each_trial_and_confirmation():
    plan = dict(method="a"*64, asOf="2027-01-01", until="2027-02-01", cells={}, variants={})
    model = lab.cells(group(-4))
    assert lab._next(DAY,"a"*64,plan,dict(released=False),model,{})==plan
    keep = lab._next("2027-02-01","a"*64,plan,dict(released=True,nomination="D"),model,{})
    assert keep["until"]=="2027-03-01" and keep["cells"]=={} and keep["asOf"]==plan["asOf"]
    new = lab._next("2027-02-01","a"*64,plan,dict(released=True,nomination=None),model,{})
    assert new["cells"]["premium"]["action"]=="avoid" and new["asOf"]=="2027-02-01"


@pytest.mark.parametrize("net,runner,expected", [(100,1,"protect"),(100,0,"confirm"),(-2,1,"confirm"),(0,1,"confirm")])
def test_one_variant_at_a_time(net,runner,expected):
    base = dict(valid=True, missed=0, lost=0, runners=1, drawdown=0, net=0)
    ds = [dict(day=f"2027-01-{i:02}",branches=dict(srPaper=dict(mode="protect",base=base,
               test=dict(base,net=net,runners=runner)))) for i in range(4,12)]
    assert lab._book_choices(ds,{},False)[0]["srPaper"]=="protect"
    assert lab._book_choices(ds,{},True,through="2027-01-29")[0]["srPaper"]==expected


def test_publish_seals_journal_and_hides_portfolios(tmp_path, generated, monkeypatch):
    helper["project"](tmp_path, generated[0])
    assert er.capture_open(tmp_path, datetime(2027,1,4,8,10))
    spec, _ = er.window(DAY)
    empty = dict(valid=True,net_rs=0,trades=0,won=0,lost=0,full_depth_trades=0,
                 touch_legs=0,runners=0,max_drawdown_rs=0)
    ledger = {key:dict(empty) for key in [spec["live"], *spec["challengers"]]}
    monkeypatch.setattr(evolution_accounts,"analyze",lambda *a,**k:dict(accounts=deepcopy(ledger)))
    card = dict(day=DAY,today=[dict(data,account=key,true_fill=True,has_journal=True) for key,data in ledger.items()])
    report, view = ev.publish(tmp_path, card)
    saved = ev._summary(er.folder(tmp_path),DAY)
    assert saved["automation254"]["clean"] and saved["automation254"]["accounts"]["today"]["values"]["C"]["trades"]==1
    public = er.read(er.folder(tmp_path)/"latest.json")
    assert public["automation"]["learning"]["priced"]==2 and "today" not in public["automation"]["accounts"]
    assert report["done"] == 1 and not report["over"]
    assert not any(k in public["automation"] for k in ("plan","version","branches"))
    assert "automation254" not in json.dumps(public)
    assert "totals" not in json.dumps(public["automation"]["accounts"])
    # Even when an independent trial releases first, the other round is still sealed.
    view["automation"]["variants"]=[dict(book=spec["challengers"][0],status="winner",reason="private")]
    assert ev._dashboard(view)["automation"]["variants"][0]["status"]=="Sealed"
    assert view["automation"]["variants"][0]["status"]=="winner"
    p = tmp_path/"evidence"/f"evolution-{DAY}.jsonl"
    p.write_bytes(p.read_bytes()[:-1])
    with pytest.raises(ValueError):
        lab.read(p,DAY)


def test_python_plan_reaches_next_worker_without_changing_pair(tmp_path):
    def worker(name, policy=None, suffix="", pending=False):
        folder = tmp_path/name
        folder.mkdir()
        if policy:
            base, day = er.folder(folder), "2026-12-22"
            er.write(base/"latest.json",dict(day=day,round=dict(review_pending=pending)))
            record = dict(schema=1,day=day,automation254=dict(plan=policy))
            er.write(base/"days"/(day+".json"),dict(record,digest=er._digest(record)))
        return json.loads(subprocess.check_output(["node",str(Path(__file__).with_name("handoff254.cjs")),
                                                   str(folder),suffix]))
    original = worker("empty")
    model = lab.cells([dict(s,day=s["day"].replace("2027-01","2026-12"))
                       for s in group(-4, family="apex_edge")])
    assert model["apex_edge"]["action"] == "avoid"
    plan = lab._next("2026-12-22",original["method"],lab.EMPTY,
                     dict(released=True,nomination=None),model,{})
    revised = worker("primary", plan)
    assert revised["plan"] == plan and revised["withheld"] == ["C","D"]
    assert revised["books"] == ["A0","B","apex_edge_base","apex_edge_test"]
    for name,kw in (("secondary",dict(suffix="_42006")), ("provisional",dict(pending=True)),
                    ("changed",{})):
        bad = dict(plan,method="0"*64) if name=="changed" else plan
        assert worker(name,bad,**kw)==original
