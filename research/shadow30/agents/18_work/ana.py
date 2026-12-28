import pickle,sys,numpy as np
DAYS,R=pickle.load(open(sys.argv[1],'rb')); rng=np.random.default_rng(1); H=DAYS[len(DAYS)//2]; ix={d:i for i,d in enumerate(DAYS)}
def st(v):
    c=np.array([x[2] for x in v]); di=np.array([ix[x[0]] for x in v]); s=np.bincount(di,c,len(DAYS)); n=np.bincount(di,minlength=len(DAYS))
    i=rng.integers(0,len(DAYS),(2000,len(DAYS))); q=s[i].sum(1)/np.maximum(1,n[i].sum(1)); h=np.array([x[0]<H for x in v]); od=di%2==0
    yr=[f'{y} {c[[x[0][:4]==y for x in v]].mean():+.2f}' for y in ('2024','2025','2026') if any(x[0][:4]==y for x in v)]
    return f'n={len(c)} lost={(c<=0).sum()} avg={c.mean():+.2f} ({np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f}) halves {c[h].mean():+.2f}/{c[~h].mean():+.2f} odd/even {c[od].mean():+.2f}/{c[~od].mean():+.2f} no5 {np.sort(c)[:-5].mean():+.2f} '+' '.join(yr)
for n in R:
    if n!='SHIFT': print(f'{n:28}',st(R[n]))
def dy(v):
    o={}
    for d,m,c,s in v: o[d]=o.get(d,1)*(1+c/100)
    return np.array([(o.get(d,1)-1)*100 for d in DAYS])
def rd(keep,drop,n=2000):
    a=np.array([x[2] for x in keep+drop]); m=np.array([x[2] for x in keep]).mean(); k=len(keep); q=np.array([rng.permutation(a)[:k].mean() for _ in range(n)]); return f'kept {m:+.2f}, equal random drop as good in {100*(q>=m).mean():.0f} %; dropped avg {np.mean([x[2] for x in drop]):+.2f}; winners lost {sum(x[2]>0 for x in drop)}'
print('leader old move:',rd(R['leader pb fresh'],R['leader pb age>11'])); a=dy(R['leader pb fresh']+R['leader pb age>11']); b=dy(R['leader pb fresh']); z=b-a; print('  day gain %.2f halves %.2f/%.2f'%(z.mean(),z[:len(z)//2].mean(),z[len(z)//2:].mean()))
al=R['leader pb fresh']+R['leader pb age>11']
for c in (8,13):
    dr=R[f'leader pb age>{c}']; s=set(x[:2] for x in dr); print('  cut',c,rd([x for x in al if x[:2] not in s],dr))
print('req:',rd(R['pb req kept'],R['pb req refused'])); print('push:',rd(R['push with trend'],R['push other']))
def pair(a,b):
    A,Bv=R[a],R[b]; w=np.array([y[2]-x[2] for x,y in zip(A,Bv)]); z=dy(Bv)-dy(A); i=rng.integers(0,len(z),(2000,len(z))); q=z[i].mean(1); h=np.array([x[0]<H for x in A]); print(f'{b} - {a}: a trade {w.mean():+.2f} (halves {w[h].mean():+.2f}/{w[~h].mean():+.2f}), changed {(w!=0).sum()}, saved {sum(x[2]<=0<y[2] for x,y in zip(A,Bv))} lost {sum(y[2]<=0<x[2] for x,y in zip(A,Bv))}; day {z.mean():+.2f} ({np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f})')
for a,b in (('pb base','pb tt8'),('pb base','pb mh15'),('rnd base','rnd tt8'),('rnd base','rnd mh15'),('pb nolevel','pb level real')): pair(a,b)
S=np.array([s for _,s in R['SHIFT']]); re=np.array([x[2] for x in R['pb level real']]); no=np.array([x[2] for x in R['pb nolevel']]); g=(S-no[:,None]).mean(0); m=(re-no).mean(); h=np.array([x[0]<H for x in R['pb nolevel']])
print(f'levels: real {m:+.3f} a trade, moved {g.mean():+.3f}, real beats {100*(g<m).mean():.0f} % of 30 draws; halves real-moved {(re-S.mean(1))[h].mean():+.3f}/{(re-S.mean(1))[~h].mean():+.3f}')
