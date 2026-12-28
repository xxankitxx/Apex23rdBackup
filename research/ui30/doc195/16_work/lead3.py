# The friendly figure on expiry days in the EARLIER half, where it was not found (Thursday, or the session before when Thursday is a holiday). lead3.py <folder>
from stats16 import *
import datetime as dt
S=sys.argv[1]
def expiry(D):
    s=set(D); e=set()
    for d in D:
        x=dt.date.fromisoformat(d); wd=3 if d<"2025-09-01" else 1; t=x+dt.timedelta((wd-x.weekday())%7)                # the coming Thursday (Tuesday from September 2025)
        while t.isoformat() not in s and t>x: t-=dt.timedelta(1)
        if t==x: e.add(d)
    return e
for nm,lab in (("r","index"),("fut","nearest future"),("q","46 newest days, index"),("f1","made-up 1"),("f2","made-up 2")):
    _,_,(P,PC),D=tables(S,nm); E=expiry(D); z=lambda q:np.nan_to_num(P[:,PC.index(q)].astype(float)); b=.045*(z("Ds")*z("Ss")-z("Dr")*z("Sr")); day=P[:,0].astype(int); ex=np.array([d in E for d in D])[day]; mid=20+(len(D)-20)//2 if nm!="q" else 0; W=np.random.default_rng(195).multinomial(len(D),np.ones(len(D))/len(D),size=4000).astype("f4"); o=[]
    for h,hm in (("first half",day<mid),("second half",day>=mid)):
        for k,km in (("expiry",ex),("other",~ex)):
            m=(abs(b)>=1)&hm&km
            if m.sum()<5: continue
            x=np.sign(b[m])*P[m,PC.index("n30")]; A,B=np.bincount(day[m],x,len(D)).astype("f4"),np.bincount(day[m],minlength=len(D)).astype("f4"); q=(W@A)/np.maximum(W@B,1e-9); o.append(f"{h} {k}: {int(m.sum())} looks {x.mean():+.1f} ({np.percentile(q,2.5):+.1f} to {np.percentile(q,97.5):+.1f}) right {100*(x>0).mean():.0f}")
    print(lab,"| expiry days",len([d for d in D if d in E]),"|"," | ".join(o))
