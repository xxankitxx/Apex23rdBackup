# walk-forward check on ALL paper trades of the open sessions: does a reading separate good from bad, day by day?
import sys; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_learn']
import quick as Q, bench as B, numpy as np
from b3 import *
class Col(Pol):
    feat=True
    def go(p,s): return None
import b3
cur=[]
class C2(Col):
    def init(p): cur.append(p); p.e=defaultdict(float); p.K=[]
    def day(p,s): p.K.append(skill(s.past)); Elo.day(p,s); p.E=getattr(p,"E",[]); p.E.append(dict(p.e))
Q.run(C2); p=cur[0]; p.B._close(B.load()["data"][B.load()["days"][-1]] and (0,0,B.load()["data"][B.load()["days"][-1]]["sum"])); H=p.B.H; print(len(H),len(p.K))
O=defaultdict(list)   # reading -> per day (book group -> diff)
grp={"all":lambda b:True,"c20/edge/orb":lambda b:b.startswith(("c20","apex","edge","spot_orb","fx","t28","ch_"))}
for n in range(3,len(H)):
    d=H[n]; k=p.K[n]; e=p.E[n]; top=set(sorted(e,key=lambda b:-e[b])[:25]); X,r,w,bk=stack(H[:n]); Y=None; mu,sd=X.mean(0),X.std(0)+1e-9; g=Gate.__new__(Gate); Z=np.clip((X-mu)/sd,-4,4); q=np.clip((d.X-mu)/sd,-4,4); V={}
    for c in (Logit,LogitFade,Ridge,NB,KNN,Tree,Boost,BigLoss,Centroid,Novel,Forest,LDA): V[c.__name__]=c.fit(g,Z,r,w,bk)(q)
    print(n,flush=True) if n%9==0 else 0
    a=(d.i[None]<d.i[:,None]); lv=a&(d.o[None]>d.i[:,None]); rc=a&(d.i[None]>d.i[:,None]-900); s=np.where(d.rr[None]==d.rr[:,None],1,-1).astype('f4'); other=d.book[None]!=d.book[:,None]
    ks=np.array([k.get(b,0) for b in d.book]); ks=ks.astype('f4'); lv=lv.astype('f4')*s; rc=rc.astype('f4')*s; V['GoodLive']=lv@np.maximum(ks,0); V["Elo"]=lv@np.array([b in top for b in d.book]).astype('f4'); V["Skillrecent"]=rc@ks; V["Badrecent"]=-rc@(ks<-.3).astype('f4'); V["AllLive"]=lv.sum(1); V["own skill"]=ks
    for i in range(NF): V["f:"+FN[i]]=d.X[:,i]
    for gn,gf in grp.items():
        u=np.array([gf(b) for b in d.book]); y=np.clip(d.r,-15,25)
        for nm,v in V.items():
            lo,hi=np.quantile(v[u],[.3,.7]); A,Bb=y[u&(v>=hi)],y[u&(v<=lo)]
            O[nm,gn].append(A.mean()-Bb.mean() if len(A) and len(Bb) else 0)
for gn in grp:
    print(gn)
    for (nm,g2),v in sorted(O.items(),key=lambda z:-np.mean(z[1])/np.std(z[1])):
        if g2==gn: v=np.array(v); print("  %-14s top30-bottom30 %+.2f t %+.2f days+ %d/%d halves %+.2f %+.2f"%(nm,v.mean(),v.mean()/v.std()*len(v)**.5,(v>0).sum(),len(v),v[:12].mean(),v[12:].mean()))
