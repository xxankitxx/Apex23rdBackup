"""What happens after the 10 % stop, and the PP exit (Vibe-Trading docs, first priority) on Opening range."""
import pickle, numpy as np
R="D:/ApexOptions/research/box1jan/"; A=sorted(pickle.load(open(R+"older_g.pkl","rb"))); Z=pickle.load(open(R+"recent_g.pkl","rb"))
def walk(t,tg,sl,mins):
    """minute bars, stop first inside a minute; starts the minute after the buy"""
    i=t['i']//60+1; w=t['bar'][i:min(345,i+mins)]; last=None
    for h,l,c in w:
        if not np.isfinite(c): continue
        if l<=-sl: return min(-sl,c if c<-sl else -sl)-.51
        if h>=tg: return tg-.51
        last=c
    return (last if last is not None else t['ret'])-.51
def s(a): a=np.array(a); return f"lost {(a<=0).sum():3}/{len(a):3} {100*(a<=0).mean():3.0f}% avg {a.mean():+5.2f} +-{1.96*a.std()/len(a)**.5:.2f}"
for n,V in(("older",A),("live weeks",Z)):
    P=[t for _,_,q in V for t in q if t['b']=='apex_edge']; st=[t for t in P if t['why'].startswith('STOP')]
    for nm,ok in(("expiry day",lambda t:t['dte']==0),("other days",lambda t:t['dte']>0)):
        x=[t for t in st if ok(t)]; al=[t for t in P if ok(t)]; back=tgt=0
        for t in x:
            i=t['o']//60+1; w=t['bar'][i:min(345,t['i']//60+31),0]; w=w[np.isfinite(w)]
            if len(w): back+=w.max()>=0; tgt+=w.max()>=20
        print(f"{n:10} {nm}: {len(x)}/{len(al)} stopped; later, inside the same 30 minutes, {back} were back at the buying price, {tgt} reached +20 % | stop = {np.median([t['g']['stop_pts'] for t in al]):.0f} Nifty pts = {np.median([t['g']['stop_sig'] for t in al]):.2f} of a usual 30-min move; median minutes to the stop {np.median([(t['o']-t['i'])/60 for t in x]):.0f}")
        for sl,tg in((10,20),(15,30),(20,20),(20,40),(30,30)): print(f"      stop {sl} target {tg}: {s([walk(t,tg,sl,30) for t in al])}")
    O=[t for _,_,q in V for t in q if t['b']!='apex_edge']
    print(f"{n:10} OPENING RANGE own exit {s([t['ret'] for t in O])} | +20/-10/30 min (PP) {s([walk(t,20,10,30) for t in O])}")
