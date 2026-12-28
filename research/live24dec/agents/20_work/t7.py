"""Report 10's random buys, split by whether they came BEFORE or AFTER the real signal of the same trade (a buy before the signal, on the side the later move chose, uses the future)."""
import json,numpy as np
for f in('../10_work/hist_out.jsonl','../10_work/live_out.jsonl'):
    cur=None;G={'before':[], 'before30':[], 'after':[], 'after30':[]};real=[]
    for l in open(f):
        r=json.loads(l)
        if r['kind']=='real': cur=r;real.append((r['day'],r['ret']));continue
        if cur is None or r['day']!=cur['day'] or r['rr']!=cur['rr']: print('order?');continue
        k='before' if r['i']<cur['i'] else 'after';G[k].append((r['day'],r['ret']))
        if abs(r['i']-cur['i'])<=1800:G[k+'30'].append((r['day'],r['ret']))
    print(f,'real',len(real),'%.2f'%np.mean([x[1] for x in real]),{k:(len(v),'lost %d'%sum(x[1]<.51 for x in v),'%.2f'%np.mean([x[1] for x in v])) for k,v in G.items()})
    rng=np.random.default_rng(1);D=sorted({x[0] for x in real});ix={d:i for i,d in enumerate(D)}
    def agg(v):
        s=np.zeros(len(D));n=s.copy()
        for d,x in v:
            if d in ix:s[ix[d]]+=x;n[ix[d]]+=1
        return s,n
    a=agg(real);w=rng.integers(0,len(D),(4000,len(D)))
    for k in G:
        b=agg(G[k]);z=a[0][w].sum(1)/a[1][w].sum(1)-b[0][w].sum(1)/b[1][w].sum(1);print('   real less random',k,'%.2f'%(a[0].sum()/a[1].sum()-b[0].sum()/b[1].sum()),'95%% %.2f to %.2f'%tuple(np.quantile(z,[.025,.975])))
