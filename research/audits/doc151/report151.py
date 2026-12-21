"""Audit of entry decisions and paired account outcomes. Called by run.py after close."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv, json
import score, verify
from metrics import compare, stats_for
from worker import ASOF, TRACK, sha, write

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"doc150"/"results"
BASE=score.BASE
C,P,E,J="conductor","trial_plan_pressure","trial_entry","trial_entry_plan_pressure"
assert set((C,P,E,J))==TRACK
LABEL={C:"Summit",P:"Exits + Pressure",E:"Entry",J:"Entry + Exits + Pressure"}


def identity(x):
    return x["day"],x["contract"],float(x["tin"])


def runner(t):
    return float(t["exit"])>=1.2*float(t["entry"])-1e-8


def stalled(t):
    return float(t["peak_pct"])<3 and float(t["touch_pnl"])<0


def benchmark():
    path=PRIOR/"trades.csv"
    assert sha(path)==score.data(PRIOR/"verification.json")["files"][path.name]
    with path.open(encoding="utf-8-sig",newline="") as f:
        raw=[r for r in csv.DictReader(f) if r['status']=='scored' and r["account"] in (C,P)]
    ref={identity(x):x for x in raw if x["account"]==C}
    assert len(ref)==237 and sum(map(stalled,ref.values()))==43 and sum(map(runner,ref.values()))==32
    return raw,ref


def controls(trades):
    rows,ref=benchmark()
    changes=[]
    for k in (C,P):
        prior={identity(x):x for x in rows if x["account"]==k}
        new={identity(x):x for x in trades if x["account"]==k and x["day"]<ASOF and x["status"]=="scored"}
        for key in sorted(prior.keys()|new.keys()):
            a,b=prior.get(key,{}),new.get(key,{})
            fields=[f for f in ("source","reason") if a.get(f)!=b.get(f)]
            if a and b:
                fields.extend(f for f in ("qty","entry","exit","tout","gross","touch_pnl")
                              if abs(float(a[f])-float(b[f]))>.0001)
            changes.append(dict(day=key[0],contract=key[1],tin=key[2],account=k,
                                match=bool(a and b and not fields),differences=" ".join(fields)))
    score.save("controls",changes)
    return sum(not x["match"] for x in changes),ref


def audit(day,p,run,index,ts,counts):
    meta=score.data(p/"run.json")
    assert meta["runner"]==sha(BASE/"code/worker.py")
    assert run["packets"]==run["independent_packets"] and not run["missing_depth_matches"]
    assert not run["failed_checks"] and not run["unresolved"]
    assert not any("FAULT " in line or "Traceback" in line for line in
                   (p/"worker.log").read_text("utf8",errors="replace").splitlines())
    for name,h in meta['parts'].items():
        assert verify.digest(score.ROOT/"data/ticks"/name)==h
        counts["tape_parts"]+=1
    if day<ASOF:
        old=next((BASE.parent/"doc150").glob(day+"*/engine.json")).parent
        prev=score.data(old/"run.json")
        assert prev["parts"]==meta["parts"] and prev["seed"]==meta["seed"]
    paper=score.data(p/"paper"/(day+".json"))
    events={(e["book"],e["tin"],e["kind"]):e for e in map(json.loads,(p/"depth.jsonl").read_bytes().splitlines())}
    for k in LABEL:
        orders=paper[k]["trades"]
        assert len(orders)==len(ts[day,k])
        for mode in ("touch","depth"):
            account=D(100000)
            for raw,z in zip(orders,ts[day,k]):
                assert raw["t_in"]==z["tin"] and raw["key"]==z["contract"]
                assert (raw.get("trigger_t") or raw["t_in"])<=raw["t_in"]<=raw["t_out"]
                if mode=="touch" and "entry" in k:
                    note=raw.get("entry_model")
                    assert note and not note["veto"] and note["action"] in ("fallback","keep"),(day,k,z["n"])
                    assert note.get("at",raw["t_in"])<=raw["t_in"]
                if mode+"_pnl" not in z:
                    assert mode=="depth" and index[day,k][mode] is None
                    account=None
                    break
                q=z[mode+"_qty"]
                assert q>0 and q%65==0
                if mode=="depth":
                    buys=events[k,z["tin"],"buy"]["levels"]
                    sells=events[k,z["tin"],"sell"]["levels"]
                else:
                    buys=[(raw["entry_ask"],q+65)]
                    sells=[(raw["exit_bid"],q)]
                x,y=verify.available(q,buys),verify.available(q,sells)
                extra=verify.available(q+65,buys+[(buys[-1][0],65)])
                paid=x*D("1.00003")+verify.service(q,x)
                assert paid<=account+D(".0000001") and extra*D("1.00003")+verify.service(q+65,extra)>account-D(".0000001")
                pnl=y*D(".9985")-verify.service(q,y)-paid
                account+=pnl
                verify.match(pnl,z[mode+"_pnl"])
                verify.match(y-x-pnl,z[mode+"_charges"])
                verify.match(account,z[mode+"_capital"])
                counts[mode+"_checks"]+=1
            if account is not None:
                verify.match(account-D(100000),index[day,k][mode])


def assess(ref,trades,refusals):
    pairs=[]
    for k in LABEL:
        observed={identity(x):x for x in trades if x["account"]==k and x["status"]=="scored" and x["day"]<ASOF}
        for i in sorted(ref.keys()|observed.keys()):
            a,b=ref.get(i),observed.get(i)
            cause=None
            if a:
                token=(i[0],k,a["source"],i[1],float(a["trigger_t"] or a["tin"]))
                cause=token in refusals
            pairs.append(dict(account=k,day=i[0],contract=i[1],tin=i[2],original=bool(a),
                    non_mover=bool(a and stalled(a)),runner=bool(a and runner(a)),entered=bool(b),
                    direct_veto=cause,still_runner=bool(b and runner(b)),new_stall=bool(b and stalled(b)),
                    original_net=float(a["touch_pnl"]) if a else None,new_net=b["touch_pnl"] if b else None))
    return pairs


def report():
    coverage,done,daily,trades,runs,_,_,issues=score.score()
    assert set(done)==set(coverage["days"]) and not issues
    idx={(x["day"],x["account"]):x for x in daily}
    ts=defaultdict(list)
    for x in trades:
        ts[x["day"],x["account"]].append(x)
    counts=Counter()
    logs,declined=[],set()
    for run in runs:
        d=run["day"]
        p=done[d]
        audit(d,p,run,idx,ts,counts)
        for k in (E,J):
            for line in (p/"paper"/f"{k}_{d}.jsonl").read_bytes().splitlines():
                z=json.loads(line)
                if z["event"] not in ("entry_model","entry_review","entry_declined"):
                    continue
                facts=z.pop("reading",{})
                assert facts.get("action")!="error",(d,k,z)
                if z["event"]=="entry_declined":
                    declined.add((d,k,z['book'],z['key'],z['trigger']))
                logs.append(dict(day=d,account=k,**z,**{f"model_{x}":v for x,v in facts.items()}))
    score.save("signals",logs)
    diff,ref=controls(trades)
    pairs=assess(ref,trades,declined)
    score.save("targets",pairs)
    valid=[r["day"] for r in runs if r["status"]=="scored" and all(idx[r["day"],k]["touch"] is not None for k in LABEL)]
    assert ASOF in valid
    rows=[]
    for d in sorted(done):
        row=dict(day=d,status=idx[d,C]["status"],sample="new" if d>=ASOF else "previous")
        for k,label in LABEL.items():
            x=idx[d,k]
            for field in ("trades","touch_wins","touch_losses","touch_won","touch_lost","touch_charges","touch","depth","stress"):
                row[label+" "+field]=x.get(field)
            if d in valid:
                row[label+" vs Summit"]=round(x["touch"]-idx[d,C]["touch"],2)
                row[label+" vs Exits + Pressure"]=round(x["touch"]-idx[d,P]["touch"],2)
        rows.append(row)
    score.save("comparison",rows)
    groups={"all":valid,"previous":[d for d in valid if d<ASOF],"fresh":[d for d in valid if d>=ASOF],
            "intact":[r['day'] for r in runs if r['day'] in valid and not r["packet_errors"] and not r["dropped"]]}
    stats=[]
    for name,ds in groups.items():
        for mode in ("touch","depth","stress"):
            sample=[d for d in ds if all(idx[d,k][mode] is not None for k in LABEL)]
            if not sample:
                continue
            for k in LABEL:
                s=stats_for([idx[d,k] for d in sample],mode)
                selected=[t for d in sample for t in ts[d,k]]
                stats.append(dict(account=k,group=name,price=mode,**s,
                    runners=sum(map(runner,selected)),stalled=sum(float(t[mode+"_pnl"])<0 and t["peak_pct"]<3 for t in selected)))
    score.save("summary",stats)
    score.save("paired",[compare(valid,idx,"touch",a,b) for a,b in ((C,E),(C,J),(P,J),(P,E),(C,P))])
    result={}
    for k in LABEL:
        matched=[x for x in pairs if x['account']==k]
        result[k]=dict(stalls_absent=sum(x["non_mover"] and not x["entered"] for x in matched),
            direct_stall_rejections=sum(x["non_mover"] and not x["entered"] and x["direct_veto"] for x in matched),
            runners_retained=sum(x["runner"] and x["still_runner"] for x in matched),
            runners_missed=sum(x["runner"] and not x["entered"] for x in matched),
            replacement_stalls=sum(x["new_stall"] and not x["original"] for x in matched))
    write(score.OUT/"verification.json",dict(checks=counts,reference_differences=diff,targets=result,
            frozen=sha(BASE/"frozen.json"),outputs={p.name:sha(p) for p in score.OUT.glob("*.csv")}))
    print("Control differences requiring review",diff,"Verified",dict(counts),result)
