import json,numpy as np,pandas as pd
R=[json.loads(l) for l in open('hist.jsonl')]; rng=np.random.default_rng(2); days=sorted({r['day'] for r in R}); half=days[len(days)//2]; print('halves split at',half)
Q=[q for q in R[0] if q.startswith('(')]
r0=[r for r in R if r['kind']=='real']; print('check base vs study',np.mean([abs(r['base']+.51-r['chk']) for r in r0]).round(4),len(r0))
def ci(v,d):
    u,inv=np.unique(d,return_inverse=True); S=np.bincount(inv,v); N=np.bincount(inv); i=rng.integers(0,len(u),(2000,len(u))); q=S[i].sum(1)/N[i].sum(1); return np.percentile(q,[2.5,97.5])
for kd in('real','rand'):
    x=[r for r in R if r['kind']==kd]; d=np.array([r['day'] for r in x]); b=np.array([r['base'] for r in x]); a=d<half
    print(f"\n{kd} n {len(x)} days {len(set(d))} base {b.mean():+.2f} lost {(b<=0).sum()} | cheapest 60/120 median {np.median([r['lo'][0] for r in x]):+.2f} {np.median([r['lo'][1] for r in x]):+.2f} | average change 60/120/300 s "+' '.join(f"{np.mean(v):+.2f} ({ci(np.array(v),d)[0]:+.2f} to {ci(np.array(v),d)[1]:+.2f})" for v in zip(*[r['av'] for r in x])))
    for q in Q:
        w=np.array([r[q] if r[q] is not None else 0. for r in x]); sk=np.array([r[q] is None for r in x]); c=w-b; l=ci(c,d)
        print(f"{q:16} change {c.mean():+.2f} ({l[0]:+.2f} to {l[1]:+.2f}) 1st {c[a].mean():+.2f} 2nd {c[~a].mean():+.2f} | skipped {sk.sum()} winners {(b[sk]>0).sum()} big {(b[sk]>=15).sum()} skipped avg {b[sk].mean() if sk.any() else 0:+.2f} taken avg {w[~sk].mean():+.2f} winners lost {((b>0)&(w<=0)).sum()} losers saved {((b<=0)&((w>0)|sk)).sum()}")
