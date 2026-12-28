import json,numpy as np,collections; W='D:/ApexOptions/research/shadow30/agents/04_work/'
R=[json.loads(l) for l in open(W+'two.jsonl')]; print('days',len(R),'skipped',sum('skip' in r for r in R)); R=sorted([r for r in R if 'skip' not in r],key=lambda r:r['day']); F=.51
print('expiry',sum(r['exp'] for r in R),'from',R[0]['day'],'to',R[-1]['day'],'trades',sum(len(r['tr']) for r in R))
cp=lambda v:(np.prod([1+(x-F)/100 for x in v])-1)*100 if len(v) else 0.
rng=np.random.default_rng(1)
def rep(nm,old,new,ch):
    # weight: expiry days are over-sampled -> give both the plain mean and the mean for a natural mix (1 in 5 expiry)
    z=np.array(new)-np.array(old); e=np.array([r['exp'] for r in R]); wt=np.where(e,.2/e.mean(),.8/(1-e.mean())); m=(z*wt).mean(); i=rng.integers(0,len(z),(3000,len(z))); q=(z[i]*wt[i]).mean(1); y=np.array([r['day']<'2025-11-01' for r in R])
    print(f"{nm:9} changed {ch:4} day gain {m:+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}) odd {(z*wt)[::2].mean():+.2f} even {(z*wt)[1::2].mean():+.2f} first year {(z*wt)[y].mean():+.2f} second {(z*wt)[~y].mean():+.2f} | expiry {z[e].mean():+.2f} other {z[~e].mean():+.2f}")
for b in('RG','LT'):
    t=[x for r in R for x in r['tr']]; print('==',b,'avg none %.2f A1 %.2f (after costs)'%(np.mean([x['r'][b+':none'] for x in t])-F,np.mean([x['r'][b+':A1'] for x in t])-F))
    for s in 'A1 A2 A3 B15 B25 B40 D3 D6 D9 E16 E20 E30 G'.split():
        o=b+(':none' if s[0]=='A' else ':A1'); n=f'{b}:{s}'; ch=[(x['r'][o],x['r'][n]) for x in t if abs(x['r'][o]-x['r'][n])>.01]
        rep(s,[cp([x['r'][o] for x in r['tr']]) for r in R],[cp([x['r'][n] for x in r['tr']]) for r in R],len(ch)); c=np.array(ch); 
        if len(c): print(f"          trade sum {(c[:,1]-c[:,0]).sum():+.0f}, per changed {(c[:,1]-c[:,0]).mean():+.2f}, L>W {((c[:,0]<=F)&(c[:,1]>F)).sum()} W>L {((c[:,0]>F)&(c[:,1]<=F)).sum()}")
    a=np.array([x['r'][b+':none'] for x in t]); g=(np.array([x['r'][b+':rand'] for x in t])-a[:,None]).sum(0); print('  moved levels, sum of change, 8 draws:',np.sort(np.round(g)),'real A1',round(sum(x['r'][b+':A1'] for x in t)-a.sum()))
    for T in(10,20,30):
        c=[x['r'][b+':C'][1]-F for x in t if b+':C' in x['r'] and x['r'][b+':C'][0]<=T*60]; print('  C',T,'added',len(c),'lost',sum(v<=0 for v in c),'avg %.2f sum %.0f'%(np.mean(c),sum(c)))
rt=lambda r,k:[x['ret'] for x in r[k]]
du=[cp(rt(r,'bo' if r['exp'] else 'pb')) for r in R]
rep('F1 pb all',du,[cp(rt(r,'pb')) for r in R],0); rep('F2 bo all',du,[cp(rt(r,'bo')) for r in R],0); rep('F3 swap',du,[cp(rt(r,'pb' if r['exp'] else 'bo')) for r in R],0)
for k in('pb','bo'):
    for e in(True,False): v=[x-F for r in R if r['exp']==e for x in rt(r,k)]; print(k,'expiry' if e else 'other','trades',len(v),'avg after costs %.2f'%np.mean(v),'lost',sum(q<=0 for q in v),'day avg %.2f'%np.mean([cp(rt(r,k)) for r in R if r['exp']==e]))
v=[x for r in R for x in r['tr']]; print('lvl_trail itself: trades',len(v),'avg %.2f'%(np.mean([x['ret'] for x in v])-F),'losing days',sum(cp([x['ret'] for x in r['tr']])<0 for r in R if r['tr']),'of',sum(bool(r['tr']) for r in R))
