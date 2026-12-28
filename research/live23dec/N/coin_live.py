"""The coin toss of base.py on the recorded sessions of the live window (true seconds put into minute bars)."""
import numpy as np,glob,os,csv
R="D:/ApexOptions/research/"; NB=375; rng=np.random.default_rng(5)
def mb(x):
    x=np.asarray(x,float)[:NB*60]; i=np.where(np.isfinite(x),np.arange(len(x)),0); np.maximum.accumulate(i,out=i); x=x[i].reshape(NB,60)
    return np.stack([x[:,0],np.nanmax(x,1),np.nanmin(x,1),x[:,-1]],1)
import warnings; warnings.simplefilter("ignore")
P=[r for r in csv.DictReader(open(R+"live23dec/K/trades.csv"))]; live={}
for r in P: live.setdefault(r['day'],[]).append(float(r['net_ret']))
S={}
for f in sorted(glob.glob(R+"itm5dec/out/opt_2*.npz")):
    d=os.path.basename(f)[4:14]; g=R+f"reprice7dec/out/spot_{d}.npz"
    if not os.path.exists(g): continue
    z=np.load(f,allow_pickle=True); sp=mb(np.load(g)["spot"]); K=list(z["K"].astype(float)); L=z["ltp"]; res=[]; C={}
    for m in range(30,316,5):
        if not np.isfinite(sp[m-1,3]): continue
        k=round(sp[m-1,3]/50)*50.
        if k not in K: continue
        for c in (0,1):
            o=C.setdefault((k,c),mb(L[:,K.index(k),c])); e=o[m,0]
            if not e>5: continue
            H,Lo=o[m:m+30,1]>=e*1.2,o[m:m+30,2]<=e*.9; h=np.argmax(H) if H.any() else 99; l=np.argmax(Lo) if Lo.any() else 99
            res.append((100*(o[m+29,3]/e-1) if h==l==99 else 20. if h<l else -10.)-.51)
    S[d]=res
def show(n,ds):
    s=np.array([np.nansum(S[d]) for d in ds]); c=np.array([len(S[d]) for d in ds]); i=rng.integers(0,len(ds),(4000,len(ds))); q=s[i].sum(1)/c[i].sum(1)
    print(n,"days",len(ds),"trades",c.sum(),"mean %+.2f (%+.2f to %+.2f)"%(s.sum()/c.sum(),*np.percentile(q,[2.5,97.5])))
D=sorted(S); print(D[0],D[-1]); show("before 9 Nov",[d for d in D if d<'2026-11-09']); w=[d for d in D if d>='2026-11-09']; show("live window",w)
x=[v for d in w for v in live.get(d,[])]; print("the pair on those same days: trades",len(x),"mean %+.2f"%np.mean(x))
# a drawn pair: as many coin-toss trades a day as the pair took; how often is the drawn mean at least the pair's?
n={d:len(live.get(d,[])) for d in w}; dr=np.array([np.mean(np.concatenate([rng.choice(S[d],n[d]) for d in w if n[d] and len(S[d])])) for _ in range(20000)])
print("coin-toss account with the pair's trade counts: mean %+.2f, 95 %% within %+.2f to %+.2f, at or above the pair %.4f"%(dr.mean(),*np.percentile(dr,[2.5,97.5]),(dr>=np.mean(x)).mean()))
print("\nonly the days after the two books were first put together as the live pool (28 Nov, so from 30 Nov):")
for nm,bk in (("pair",None),("Pullback","apex_edge"),("Opening range","spot_orb45")):
    for a,b in (("2026-11-09","2026-11-28"),("2026-11-30","2026-12-31")):
        t=[(r['day'],float(r['net_ret'])) for r in P if a<=r['day']<=b and r['day'] in S and (bk is None or r['book']==bk)]
        c={}; [c.__setitem__(d,c.get(d,0)+1) for d,_ in t]; y=np.array([v for _,v in t])
        q=np.array([np.mean(np.concatenate([rng.choice(S[d],k) for d,k in c.items()])) for _ in range(10000)])
        print(nm,a,"to",b,"days",len(c),"trades",len(y),"lost",(y<0).sum(),"mean %+.2f"%y.mean(),"coin toss %+.2f, at or above %.4f"%(q.mean(),(q>=y.mean()).mean()))
