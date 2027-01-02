"""Minute proxies for stopped trades and Opening Range exits. No exact fills."""
import pickle
from pathlib import Path
import numpy as np


def datasets():
    base = Path(__file__).resolve().parent
    return (sorted(pickle.loads((base / "older_g.pkl").read_bytes())),
            pickle.loads((base / "recent_g.pkl").read_bytes()))


def complete_end(t, mins):
    # The bar containing the deadline can include movement after it.
    return min(345, t["i"] // 60 + mins)


def stall(t, minutes, threshold, mode, cost):
    """Descriptive price at the last complete bar, never a claimed exit fill."""
    if t["i"] < 0 or t["o"] < t["i"]:
        return np.nan
    if t["i"] + 60 * minutes >= min(t["o"], 345 * 60):
        return t["ret"]
    end = complete_end(t, minutes)
    start = t["i"] // 60 + 1
    if end <= start or end > len(t["bar"]):
        return np.nan
    window = t["bar"][start:end]
    current = window[-1, 2]
    if not np.isfinite(current) or (mode == "best" and not np.isfinite(window[:, 0]).all()):
        return np.nan
    level = window[:, 0].max() if mode == "best" else current
    return current - cost if level < threshold else t["ret"]


def walk(t, tg, sl, mins):
    """Skip the buy minute. Stop first inside a bar. Missing path is unknown."""
    if t["i"] < 0:
        return np.nan
    start = t["i"] // 60 + 1
    end = complete_end(t, mins)
    cost = .50 if "w" in t else .51
    for pos in range(start, end):
        if pos >= len(t["bar"]):
            return np.nan
        h, l, c = t["bar"][pos]
        if not np.isfinite([h, l, c]).all():
            return np.nan
        if l <= -sl:
            return min(-sl, c) - cost
        if h >= tg:
            return tg - cost
        if pos == end - 1:
            return c - cost
    return np.nan


def paired(a, b):
    a, b = np.asarray(a), np.asarray(b)
    ok = np.isfinite(a) & np.isfinite(b)
    return a[ok], b[ok]


def s(a):
    a = np.asarray(a)
    good = a[np.isfinite(a)]
    if not len(good):
        return f"no complete results ({len(a)} missing)"
    return (f"lost {(good<=0).sum():3}/{len(good):3} {100*(good<=0).mean():3.0f}% "
            f"avg {good.mean():+5.2f} +-{1.96*good.std()/len(good)**.5:.2f}, "
            f"missing {len(a)-len(good)}")


def main():
    A, Z = datasets()
    for n,V in(("older",A),("live weeks",Z)):
        P=[t for _,_,q in V for t in q if t['b']=='apex_edge']; st=[t for t in P if t['why'].startswith('STOP')]
        for nm,ok in(("expiry day",lambda t:t['dte']==0),("other days",lambda t:t['dte']>0)):
            x=[t for t in st if ok(t)]; al=[t for t in P if ok(t)]; back=tgt=0
            for t in x:
                i=t['o']//60+1; w=t['bar'][i:complete_end(t, 30),0]; w=w[np.isfinite(w)]
                if len(w): back+=w.max()>=0; tgt+=w.max()>=20
            print(f"{n:10} {nm}: {len(x)}/{len(al)} stopped; later, inside the same 30 minutes, {back} were back at the buying price, {tgt} reached +20 % | stop = {np.nanmedian([(t.get('g') or {}).get('stop_pts', np.nan) for t in al]):.0f} Nifty pts = {np.nanmedian([(t.get('g') or {}).get('stop_sig', np.nan) for t in al]):.2f} of a usual 30-min move; median minutes to the stop {np.median([(t['o']-t['i'])/60 for t in x]):.0f}")
            for sl,tg in((10,20),(15,30),(20,20),(20,40),(30,30)): print(f"      stop {sl} target {tg}: {s([walk(t,tg,sl,30) for t in al])}")
        O=[t for _,_,q in V for t in q if t['b']!='apex_edge']
        own, pp = paired([t["ret"] for t in O], [walk(t, 20, 10, 30) for t in O])
        print(f"{n:10} OPENING RANGE own exit {s(own)} | +20/-10/30 min (PP) {s(pp)} | unpaired {len(O)-len(own)}")


if __name__ == "__main__":
    main()
