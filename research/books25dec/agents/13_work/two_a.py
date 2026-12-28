import json,numpy as np,pandas as pd,sys
rng=np.random.default_rng(9)
def ci(v,d):
    s=pd.DataFrame(dict(v=v,d=d)).groupby('d').v.agg(['sum','count']).values
    if len(s)<4: return (np.nan,)*2
    i=rng.integers(0,len(s),(4000,len(s))); return np.percentile(s[i,0].sum(1)/s[i,1].sum(1),[2.5,97.5])
def pr(n,g,odd,h1):
    v=g.gain.values; o=g.day.isin(odd); h=g.day.isin(h1); c=ci(v,g.day.values)
    print(f"  {n:34}{len(g):6}/{g.day.nunique():3}d own {g.own.mean():+6.2f} gain {v.mean():+5.2f} ({c[0]:+.2f},{c[1]:+.2f}) odd {v[o].mean():+.2f} even {v[~o].mean():+.2f} first half {v[h].mean():+.2f} second {v[~h].mean():+.2f} | better {(v>0).sum()} worse {(v<0).sum()} losers->win {((g.own<=0)&(g.own+v>0)).sum()} win->lose {((g.own>0)&(g.own+v<=0)).sum()} | no best 5 {v.sum()-np.sort(v)[-5:].sum():+.0f}")
for m in ('rec','deg','drt','hist'):
    Z=[json.loads(l) for l in open(f'two_{m}.jsonl')]; ok=sorted([z for z in Z if 'skip' not in z and (m!='hist' or z['day']<'2026-10-17')],key=lambda z:z['day']); ds=[z['day'] for z in ok]; odd=set(ds[::2]); h1=set(ds[:len(ds)//2])
    print('##',m,len(ok),'days, skipped',len(Z)-len(ok),[z['skip'] for z in Z if 'skip' in z][:3])
    T=pd.DataFrame([dict(t,day=z['day']) for z in ok for t in z['tr']])
    for bk in ('apex_edge','spot_orb45'):
        b=T[T.book==bk]
        for w,g in b.groupby('why'):
            if len(g)<5: continue
            f=np.array([[np.nan if x is None else x for x in q] for q in g.f],float); c=np.array(list(g.c))
            print(f"  after {bk:11}{w:11}{len(g):4}/{g.day.nunique()}d",' '.join(f"{a}m {np.nanmean(f[:,k]):+5.2f} random {np.nanmean(c[:,k]):+5.2f} diff ({ci((f-c)[:,k][~np.isnan(f[:,k])],g.day.values[~np.isnan(f[:,k])])[0]:+.2f},{ci((f-c)[:,k][~np.isnan(f[:,k])],g.day.values[~np.isnan(f[:,k])])[1]:+.2f})" for k,a in enumerate((5,10,30))))
        for r in ('C1','C2','C3','C5'):
            if r not in b: continue
            g=b[b[r].notna()].copy()
            if len(g)<5: continue
            g['own']=g.ret-.51; g['gain']=g[r]-g.ret; pr(r+' '+bk,g,odd,h1)
            if r=='C5': print('      C5 ends by',g.C5why.value_counts().to_dict())
    for q in ('br','coin'):
        g=pd.DataFrame([dict(day=z['day'],own=t[3]-.51,gain=t[4]-t[3],exp=any(x['exp0'] for x in z['tr'])) for z in ok for t in z[q]]); pr('C4 '+('breakout' if q=='br' else 'a buy every 15 min'),g,odd,h1)
