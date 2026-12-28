import pickle,sys,numpy as np
from collections import Counter
W="D:/ApexOptions/research/live24dec/agents/12_work/"; rng=np.random.default_rng(3)
def boot(v,n,q):          # ratio by day
    i=rng.integers(0,len(v),(8000,len(v))); return np.percentile(v[i].sum(1)/np.maximum(1,n[i].sum(1)),q)
def rep(R,names,ch,base="BASE"):
    days=sorted(R[base]); H=days[len(days)//2]; B={(d,t["b_in"]):t for d in days for t in R[base][d]}
    bs=np.array([sum(t["ret"]-ch for t in R[base][d]) for d in days])
    for nm in names:
        T=[t for d in days for t in R[nm][d]]; r=np.array([t["ret"]-ch for t in T]); w,l=r[r>0],r[r<=0]
        s=np.array([sum(t["ret"]-ch for t in R[nm][d]) for d in days]); n=np.array([len(R[nm][d]) for d in days])
        print(f"{nm}: {len(r)} trades, {len(l)} lost ({100*len(l)/len(r):.0f}%), avg win {w.mean():+.1f}, avg loss {l.mean():+.1f}, mean {r.mean():+.2f} (95% {boot(s,n,2.5):+.2f} to {boot(s,n,97.5):+.2f}), sum {r.sum():+.0f}, halves {s[[d<H for d in days]].sum():+.0f}/{s[[d>=H for d in days]].sum():+.0f}, losing days {(s<0).sum()} of {(n>0).sum()}, sum w/o best 5 {r.sum()-np.sort(r)[-5:].sum():+.0f}")
        print("   exits",{k:(c,round(float(np.mean([t['ret']-ch for t in T if t['why']==k])),1)) for k,c in Counter(t["why"] for t in T).items()})
        if "ctl" in T[0]:
            dd=[np.array([t["ret"]-t["ctl"] for t in R[nm][d] if t["ctl"]==t["ctl"]]) for d in days]; v=np.array([x.sum() for x in dd]); m=np.array([len(x) for x in dd])
            print(f"   random same side+hold: mean {np.nanmean([t['ctl'] for t in T]):+.2f}; ours minus random {v.sum()/m.sum():+.2f} (95% {boot(v,m,2.5):+.2f} to {boot(v,m,97.5):+.2f}; widened {boot(v,m,.625):+.2f} to {boot(v,m,99.375):+.2f})")
        if nm!=base:
            df=s-bs; i=rng.integers(0,len(df),(8000,len(df))); q=df[i].mean(1)*len(df)
            M=[(B[(t["day"],t["b_in"])]["ret"]-ch,t["ret"]-ch) for t in T if (t["day"],t["b_in"]) in B]; a=np.array(M)
            h=np.array([d<H for d in days])
            print(f"   vs base: day-sum diff {df.sum():+.0f} (widened {np.percentile(q,.625):+.0f} to {np.percentile(q,99.375):+.0f}), halves {df[h].sum():+.0f}/{df[~h].sum():+.0f}; same entries {len(a)}: losers->winners {((a[:,0]<=0)&(a[:,1]>0)).sum()}, winners->losers {((a[:,0]>0)&(a[:,1]<=0)).sum()}, base winners' change {(a[a[:,0]>0,1]-a[a[:,0]>0,0]).sum():+.0f}, base losers' change {(a[a[:,0]<=0,1]-a[a[:,0]<=0,0]).sum():+.0f}")
if sys.argv[1]=="2y": rep(pickle.load(open(W+"r2y.pkl","rb")),["BASE","E1","E2","E3","E4"],0)
else:
    R0=pickle.load(open(W+"sec.pkl","rb")); X={n:{d:[dict(t,b_in=t["i_in"]) for t in v[n]] for d,v in R0.items() if v} for n in ("BASE","E1","E2","E3","E4")}
    print("days",len(X["BASE"]),min(X["BASE"]),max(X["BASE"])); rep(X,["BASE","E1","E2","E3","E4"],.29)
