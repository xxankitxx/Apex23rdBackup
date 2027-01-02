"""Prospective research only. All statistics are computed by the nightly reviewer."""
from collections import defaultdict
from datetime import date
from functools import lru_cache
from math import isfinite, sqrt
from statistics import fmean, stdev, variance

from .evolution_evidence import _number

TARGETS = (5, 10, 20, 30, -5, -10, -15)
FEATURES = ("spread", "expiryDays", "delta", "ivChange", "flow", "futures", "stocks", "room")


def features(d):
    a = d["features"]
    bid, ask = a.get("bid"), a.get("ask")
    spread = (ask-bid)*200/(ask+bid) if _number(ask) and _number(bid) and ask>=bid>0 else None
    move = a.get("fChange")
    return [round(x,6) if _number(x) else None for x in (
        spread, (date.fromisoformat(d["expiry"])-date.fromisoformat(d["day"])).days,
        a.get("delta"), a.get("ivChange"), a.get("flow"),
        move * (1 if d["rr"]=="CE" else -1) if _number(move) else None, a.get("stocks"), a.get("room"))]


@lru_cache(maxsize=128)
def critical(days):
    from scipy.stats import t
    return float(t.ppf(.995, days-1))


def rates(samples, threshold):
    # Unknowns can increase the upper bound. A witnessed hit stays a hit.
    hits = missing = 0
    for row in samples:
        mark = row.get("high" if threshold>0 else "low")
        if _number(mark) and (mark>=threshold if threshold>0 else mark<=threshold):
            hits += 1
        elif not row["complete"]:
            missing += 1
    n = len(samples)
    return dict(n=n, known=hits, unknown=missing, lower=hits/n if n else None,
                upper=(hits+missing)/n if n else None)


def fit(samples, parent=None):
    days = defaultdict(list)
    for s in samples:
        days[s["day"]].append(s["ret"])
    observed = [[v for v in days[d] if v is not None] for d in sorted(days)]
    avgs = [fmean(v) for v in observed if v]
    n, size = len(avgs), sum(map(len, observed))
    if n < 5 or size < 12 or size < .8*len(samples):
        return None
    raw = fmean(avgs)
    prior = parent or {"mean":0., "win":.5}
    # More dispersion relative to dissimilarity from the parent warrants
    # more pooling. The strength is bounded and is not a fitted posterior.
    var = variance(avgs)
    strength = 2+10*var/(var+(raw-prior["mean"])**2+.25**2)
    w = n/(n+strength)
    mean = w*raw+(1-w)*prior["mean"]
    wins = fmean(fmean(x>0 for x in v) for v in observed if v)
    win = w*wins+(1-w)*prior["win"]
    margin = max(.25,critical(n)*stdev(avgs)/sqrt(n))
    # Do not allow an unpriced day to disappear. A stress cap for the
    # eligibility decision never clips real P&L or a measured mean.
    def stress(unknown):
        return [fmean(unknown if v is None else min(100,max(-100,v)) for v in days[d]) for d in sorted(days)]
    worst, best = stress(-100), stress(100)
    lower, upper = min(raw,mean,fmean(worst))-margin, max(raw,mean,fmean(best))+margin
    funded = [s for s in samples if s.get("funded", True)]
    marks = sum(s.get("marks", 36 if s["complete"] else 0) for s in funded)
    action = "observe"
    def halves(seq):
        return (fmean(seq[:len(seq)//2]), fmean(seq[len(seq)//2:]))
    runner = any((s.get("high") or 0)>=20 or s.get("laterRunner") or s.get("officialRunner") for s in samples)
    if n>=15 and size>=30 and funded and marks>=.8*36*len(funded):
        if upper<0 and max(halves(best))<0 and not runner:
            action = "avoid"
        elif lower>.25 and min(halves(worst))>.25:
            action = "prefer"
    paths = [s for s in samples if s["complete"]]
    return dict(days=n,n=size,mean=round(mean,5),raw=round(raw,5),win=round(win,6),
                weight=round(w,6),lower=round(lower,5),upper=round(upper,5),action=action,
                paths=len(paths), rates={str(k):round(rates(paths,k)["lower"],5) for k in TARGETS} if len(paths)>=12 else {},
                possible20=rates(funded,20), priced=size,total=len(samples))


def cells(obs):
    out, by = {}, defaultdict(list)
    for s in obs:
        by[s["f"]].append(s)
    # Global prior has one vote per actual contract/decision, across other
    # families. A child never borrows its own decision through a sibling.
    identities = defaultdict(set)
    for s in obs:
        if s.get("uid"):
            identities[s["uid"]].add(s["f"])
    for f, rows in by.items():
        global_cases = {}
        for j,v in enumerate(obs):
            if v["f"]!=f and f not in identities.get(v.get("uid"),()):
                global_cases[v.get("uid") or j] = v
        overall = fit(list(global_cases.values()))
        if value := fit(rows,overall):
            out[f] = value
        for reg in {v["r"] for v in rows}-{"unknown"}:
            same = [v for v in rows if v["r"]==reg]
            others = [v for v in rows if v["r"]!=reg]
            broader = fit(others,overall) or overall
            if value := fit(same,broader):
                out[f+"/"+reg] = value
            for side in {v.get("stratum") for v in same} - {None}:
                rest = fit([s for s in same if s.get("stratum")!=side],broader) or broader
                if value := fit([s for s in same if s.get("stratum")==side],rest):
                    out[f+"/"+reg+"/"+side] = value
    return out


def ridge(cases, day):
    """One fixed penalty, equal day mass, explicit missingness and deduplication.
    Freeze before evaluating future receipts. This diagnostic has no decision power.
    """
    unique = {}
    for row in cases:
        if row["day"]<=day and row.get("uid") and row.get("x") and _number(row.get("ret")):
            unique.setdefault(row["uid"],row)
    rows = list(unique.values())
    dates = defaultdict(int)
    for row in rows:
        dates[row["day"]]+=1
    result = dict(n=len(rows),days=len(dates),asOf=day)
    if len(rows)<200 or len(dates)<40:
        return result
    import numpy as np
    X=np.array([v["x"] for v in rows],dtype=float)
    y=np.array([v["ret"] for v in rows],dtype=float)
    valid=np.isfinite(X)
    weights=np.array([1/dates[v["day"]] for v in rows])
    mass=weights[:,None]*valid
    means=(np.where(valid,X,0)*mass).sum(axis=0)/np.maximum(mass.sum(axis=0),1e-12)
    diffs=np.where(valid,X-means,0)
    scale=np.maximum(np.sqrt((mass*diffs**2).sum(axis=0)/np.maximum(mass.sum(axis=0),1e-12)),1e-6)
    z=np.column_stack([np.ones(len(y)),np.clip(diffs/scale,-5,5),1-valid])
    reg=np.eye(z.shape[1])*8
    reg[0,0]=0
    coefs=np.linalg.solve((z.T*weights)@z+reg,(z.T*weights)@y)
    if np.all(np.isfinite(coefs)):
        result.update(means=means.tolist(),scale=scale.tolist(),coefs=coefs.tolist())
    return result


def score(model, row):
    if (not model or not model.get("coefs") or row["day"]<=model["asOf"] or
            row.get("error") is None or not row.get("x")):
        return None
    inputs = row["x"]
    z=[1]+[max(-5,min(5,(x-m)/s)) if x is not None else 0
           for x,m,s in zip(inputs,model["means"],model["scale"],strict=True)]+[int(x is None) for x in inputs]
    predicted=sum(x*c for x,c in zip(z,model["coefs"],strict=True))
    return round(abs(predicted-row["ret"]),6) if isfinite(predicted) else None
