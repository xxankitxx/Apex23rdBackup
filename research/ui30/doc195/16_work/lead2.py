# The friendly figure by kind of day and by chart (hindsight). lead2.py <folder>
from stats16 import *
import sqlite3
S=sys.argv[1]; con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries")); print("expiry known for",len(EXP),"days",min(EXP),max(EXP))
for nm,lab in (("r","index"),("fut","nearest future"),("f1","made-up days 1"),("f2","made-up days 2")):
    _,_,(P,PC),D=tables(S,nm); z=lambda q:np.nan_to_num(P[:,PC.index(q)].astype(float)); b=.045*(z("Ds")*z("Ss")-z("Dr")*z("Sr")); day=P[:,0].astype(int); ex=np.array([EXP.get(d)==d for d in D])[day]; mid=20+(len(D)-20)//2; W=np.random.default_rng(195).multinomial(len(D),np.ones(len(D))/len(D),size=4000).astype("f4")
    for th in (1.,.75):
        o=[]
        for h,hm in (("first half",day<mid),("second half",day>=mid)):
            for k,km in (("expiry days",ex),("other days",~ex)):
                m=(abs(b)>=th)&hm&km; x=np.sign(b[m])*P[m,PC.index("n30")]; 
                if m.sum()<5: continue
                A,B=np.bincount(day[m],x,len(D)).astype("f4"),np.bincount(day[m],minlength=len(D)).astype("f4"); q=(W@A)/np.maximum(W@B,1e-9); o.append(f"{h} {k}: {int(m.sum())} looks {x.mean():+.1f} ({np.percentile(q,2.5):+.1f} to {np.percentile(q,97.5):+.1f})")
        print(f"{lab}, readings of {th} or more, points in 30 minutes: "+" | ".join(o))
