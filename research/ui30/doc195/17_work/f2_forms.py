"""Richer forms, October and November only, one day left out at a time. Base: counting by distance / (average minute change of 30 min x root of minutes)."""
from f0 import *
import pickle
R=pickle.load(open("f1.pkl","rb"))
def curve(x): x=np.sort(x); n=len(x); return lambda r: 1-np.searchsorted(x,r,side="left")/n
def err(u,dn,M,Q,yu,yd,day,grp=None,split=False):
    g=np.zeros(len(u),int) if grp is None else grp; eu=np.zeros(Q.shape); ed=np.zeros(Q.shape)
    for d in np.unique(day):
        t=day==d; m=M(~t)                                  # movement may use the other days only
        xu,xd,r=u/m,dn/m,Q/m[:,None]
        for k in np.unique(g[t]):
            tr=~t&(g==k); te=t&(g==k)
            su,sd=(curve(xu[tr]),curve(xd[tr])) if split else (curve(np.r_[xu[tr],xd[tr]]),)*2
            eu[te]=(su(r[te])-yu[te])**2; ed[te]=(sd(r[te])-yd[te])**2
    return np.r_[eu,ed].mean(1)
tab={}
for kind in ("opt","idx"):
    a,dd=load(kind,"fit")
    for h in range(4):
        u,dn,mm,day,pp,ss,Q,yu,yd,ok=R[kind,h]; rec=mm[:,2]; e=a[ok,8].astype(int) if kind=="opt" else None
        F=lambda w: (lambda tr: w*rec+(1-w)*rec[tr].mean())
        L={"base":err(u,dn,F(1),Q,yu,yd,day),"up/down apart":err(u,dn,F(1),Q,yu,yd,day,split=True),"before/after 10:00 apart":err(u,dn,F(1),Q,yu,yd,day,(ss>=2700).astype(int))}
        if kind=="opt":
            L["expiry/other apart"]=err(u,dn,F(1),Q,yu,yd,day,e)
        for w in (.75,.5,.25,0): L["recent share %d %%"%(100*w)]=err(u,dn,F(w),Q,yu,yd,day)
        if kind=="opt": L["share 50 %, expiry/other apart"]=err(u,dn,F(.5),Q,yu,yd,day,e)
        L["share 50 %, before/after 10:00 apart"]=err(u,dn,F(.5),Q,yu,yd,day,(ss>=2700).astype(int)); L["share 50 %, up/down apart"]=err(u,dn,F(.5),Q,yu,yd,day,split=True)
        D=sorted(set(day)); dy=np.r_[day,day]
        for k,v in L.items():
            g=np.array([(L["base"]-v)[dy==x].mean() for x in D]); tab.setdefault((kind,k),[]).append((v.mean(),100*(1-v.mean()/L["base"].mean()),*(100*rng_(g)/L["base"].mean())))
    print("\n",kind,"usual movement, points per root-minute: mean %.2f, by day from %.2f to %.2f"%(rec.mean(),min(rec[day==x].mean() for x in D),max(rec[day==x].mean() for x in D)))
    for (k1,k),v in tab.items():
        if k1==kind: print("%-40s"%k," | ".join("%.5f %+5.1f %% (%+.1f to %+.1f)"%x for x in v))
# option and NIFTY in one table
for h in range(4):
    o,i=R["opt",h],R["idx",h]; xo=np.r_[o[0]/o[2][:,2],o[1]/o[2][:,2]]; xi=np.r_[i[0]/i[2][:,2],i[1]/i[2][:,2]]; f=math.sqrt(HM[h])
    print("window %g min: share reaching 0.5, 1, 1.5, 2, 3 times the movement, option"%HM[h],[round(float((xo/f>=r).mean()),3) for r in (.5,1,1.5,2,3)],"NIFTY",[round(float((xi/f>=r).mean()),3) for r in (.5,1,1.5,2,3)],"up / down option at 1:",round(float((o[0]/o[2][:,2]/f>=1).mean()),3),round(float((o[1]/o[2][:,2]/f>=1).mean()),3),"textbook",[round(math.erfc(r/math.sqrt(2)),3) for r in (.5,1,1.5,2,3)])
