# agent 08: how often did the closed level row change while a trade was held, from the recorded seconds themselves (not a rebuilt chart)?
import hdr; from hdr import *
import pickle
def f(x,d): return None if x is None else f"{x:+.{d}f}"
T=collections.Counter();H=0;C=collections.Counter()
for dd in("23","24"):
    E=pickle.load(open(f"ev{dd}.pkl","rb"));p=None;c=collections.Counter();n=0
    for r in E:
        if not r[6] or r[7] or r[10] is None: p=None;continue
        v=r[10];d=r[9];L=("sup" if r[8][1]=="PE" else "res")
        now=dict(big=f(d[2],1),big2=f(d[2],2),pts=f(d[3],1),pts2=f(d[3],2),cov=f(d[1]*15,1) if d[1] is not None else None,
                 near=v.get("room_level"),rec=(v.get("room_level"),v.get(L+"_level")==v.get("room_level") and (v.get(L+"_held"),v.get(L+"_failed"),v.get(L+"_stalled"))))
        if p and r[0]-p[0]<1.6 and r[8]==p[2]:
            n+=1
            for k in now: c[k]+=now[k]!=p[1][k]
            c["row, 1 decimal"]+=any(now[k]!=p[1][k] for k in("big","pts","cov","near")); c["new row (level and record)"]+=now["rec"]!=p[1]["rec"]
        p=(r[0],now,r[8])
    print(dd,"held second pairs",n,{k:round(3600*x/n) for k,x in c.items()},"changes an hour")
