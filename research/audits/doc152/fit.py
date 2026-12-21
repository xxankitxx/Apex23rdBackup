"""Chronological display study on existing Doc 150 fills, no engine or live feed."""
import csv, json, hashlib, math, sys, statistics
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from apex.engine import summit_odds as so, winchance as old

def extract():
    prior=HERE.parent/"doc150/results"
    f=prior/"trades.csv"
    assert hashlib.sha256(f.read_bytes()).hexdigest()==json.loads((prior/"verification.json").read_bytes())["files"][f.name]
    with f.open(encoding="utf-8-sig",newline="") as h:
        trades=[t for t in csv.DictReader(h) if t["account"]=="trial_plan_pressure" and t["status"]=="scored"]
    assert len(trades)==237
    rows=[]
    for d in sorted(set(t["day"] for t in trades)):
        cache=[]
        for path in sorted((ROOT/"data/research/ds_v2").glob(d+"*.npz")):
            with np.load(path,allow_pickle=False) as z:
                for suffix in ("","2"):
                    cache.append((z["t"],str(z["expiry"+suffix]),list(z["strikes"+suffix]),
                                   z["opt"+suffix],z["age"+suffix]))
        for t in [t for t in trades if t["day"]==d]:
            _,_,expiry,k,right=t["contract"].split("|")
            side=int(right=="PE")
            obs=[]
            for second in range(60,1801,30):
                at=float(t["tin"])+second
                if at>=float(t["tout"]):
                    break
                best=None
                for times,ex,strikes,prices,ages in cache:
                    if ex!=expiry or int(k) not in strikes:
                        continue
                    j=strikes.index(int(k))
                    i=int(np.searchsorted(times,at,side="right"))-1
                    if i>=0 and 0<=at-times[i]<=1 and (best is None or times[i]>best[0]):
                        b,a=prices[i,j,side,:2]
                        best=(float(times[i]),float(b),float(a),float(ages[i,j,side])+at-float(times[i]))
                if not best:
                    continue
                stamp,b,a,age=best
                if not (0 < b <= a and math.isfinite(a) and 0 <= age <= 5):
                    continue
                obs.append([second,100*(b/float(t["ask"])-1),100*(b/float(t["entry"])-1)])
            rows.append(dict(day=d,id=d+"/"+t["n"],src=t["source"],expiry=expiry==d,y=int(float(t["touch_pnl"])>0),obs=obs))
    return rows


def fit(rows):
    X,y,w=[],[],[]
    for t in rows:
        for sec,g,_ in t["obs"]:
            X.append(so.features(t["src"],sec,g,t["expiry"]))
            y.append(t["y"])
            w.append(1/len(t["obs"]))
    X,y,w=map(np.array,(X,y,w))
    # Unit total weight per trade. Constrain slopes so increasing the bid
    # cannot lower the estimate at any supported time.
    def loss(beta):
        z=X@beta
        return (np.sum(w*(np.logaddexp(0,z)-y*z))+np.dot(beta[1:],beta[1:]),
                X.T@(w*(expit(z)-y))+np.r_[0.,2*beta[1:]])
    p=X.shape[1]
    res=minimize(loss,np.zeros(p),jac=True,bounds=[(None,None)]*(p-2)+[(0,None)]*2,method="L-BFGS-B")
    assert res.success
    return res.x.tolist()


def stats(rows):
    return dict(n=len(rows),won=sum(t["y"] for t in rows))


def metric(rows,k):
    groups=defaultdict(list)
    for x in rows:
        groups[x["id"]].append((x["y"]-x[k])**2)
    return round(statistics.mean(statistics.mean(z) for z in groups.values()),5)


def evaluate(rows):
    days=sorted(set(t["day"] for t in rows))
    source=json.loads((ROOT/"data/learning/win_chance_rows.json").read_bytes())["rows"]
    marks=[]
    starts=[]
    for d in days:
        train=[x for x in rows if x["day"]<d]
        if len(train)<60 or len({t["day"] for t in train})<8:
            continue
        weights=fit(train)
        legacy=old._fit_model([x for x in source if x["day"]<d])
        rate=statistics.mean(x["y"] for x in train)
        for x in (t for t in rows if t["day"]==d):
            own=stats([t for t in train if t["src"]==x["src"]])
            base=so.prior(own["won"],own["n"],rate)
            meta=dict(day=d,id=x["id"],src=x["src"],y=x["y"],flat=rate,reference=base)
            starts.append(meta)
            for sec,g,g0 in x["obs"]:
                p=so.predict(weights,x["src"],sec,g,x["expiry"])
                prev=old._p(legacy,old._x(x["src"],g0,sec/60)) if legacy and x["src"] in old.FAMS else None
                marks.append(dict(**meta,sec=sec,p=p,old=prev))
    common=[x for x in marks if x["old"] is not None]
    proof=dict(days=len({x["day"] for x in marks}),trades=len({x["id"] for x in marks}),marks=len(marks),
               brier=metric(marks,"p"),flat=metric(marks,"flat"),reference=metric(marks,"reference"),
               common_trades=len({x["id"] for x in common}),old_common=metric(common,"old"),new_common=metric(common,"p"),
               entry_flat=metric(starts,"flat"),entry_source=metric(starts,"reference"))
    for name,subset in [("december",[x for x in common if x["day"]>="2026-12"]),
                        ("first_minute",[x for x in common if x["sec"]==60])]:
        if subset:
            proof[name]={k:metric(subset,k) for k in ("old","p","flat")}
    bands=[]
    counts=Counter(x["id"] for x in marks)
    random=np.random.default_rng(152)
    for i in range(5):
        z=[x for x in marks if min(4,int(round(100*x["p"],1)/20))==i]
        # Keep the same per-trade weights as the loss function. Resample
        # whole sessions so 30-second observations are never independent votes.
        daily=defaultdict(lambda:np.zeros(3))
        for x in z:
            daily[x["day"]]+=np.array([1.,x["y"],x["p"]])/counts[x["id"]]
        if not z:
            bands.append(None)
            continue
        a=np.array(list(daily.values()))
        reps=a[random.integers(0,len(a),size=(4000,len(a)))].sum(axis=1)
        low,high=np.percentile(100*reps[:,1]/reps[:,0],[5,95])
        total,wins,said=a.sum(axis=0)
        bands.append(dict(lo=i*20,hi=i*20+20,n=len({x["id"] for x in z}),days=len(a),
            happened=round(100*wins/total,1),said=round(100*said/total,1),
            low=round(float(low),1),high=round(float(high),1)))
    with (HERE/"walk_forward.csv").open("w",newline="",encoding="utf8") as f:
        w=csv.DictWriter(f,fieldnames=list(marks[0]))
        w.writeheader()
        w.writerows(marks)
    return dict(version=1,sources=so.SOURCES,days=len(days),last=days[-1],**stats(rows),proof=proof,bands=bands,
                books={s:stats([t for t in rows if t["src"]==s]) for s in so.SOURCES},
                weights=fit(rows))


if __name__=="__main__":
    rows=extract()
    tbl=evaluate(rows)
    print(tbl["proof"],tbl["bands"],tbl["books"],"trades with observations",sum(bool(x["obs"]) for x in rows))
    dest=so.TABLE if "--publish" in sys.argv else HERE/"estimate.json"
    dest.write_text(json.dumps(tbl,indent=2,allow_nan=False),"utf8")
