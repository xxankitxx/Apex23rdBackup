"""after an.py: same purchases with different exits, on all three samples; gate against random dropping; how lucky are the 30 sessions"""
from an import *
def match(H,ds,a,b):
    x,y=(H[n][H[n].day.isin(ds)] for n in(a,b));return x.merge(y,on=['day','i','rr','K'],suffixes=('','_b'))
def pr(nm,m,ds):
    d=(m.cost-m.cost_b).groupby(m.day).sum().reindex(ds).fillna(0).values;s=d[rng.integers(0,len(d),(3000,len(d)))].sum(1)
    print(f"   {nm:44} same buys {len(m)} avg {m.cost.mean():+.2f} v {m.cost_b.mean():+.2f} | total {d.sum():+.0f} (90% {np.percentile(s,5):+.0f} to {np.percentile(s,95):+.0f}) odd {d[::2].sum():+.0f} even {d[1::2].sum():+.0f} without best day {d.sum()-d.max():+.0f}")
for pn,(ds,H) in P.items():
    ds=[d for d in ds if d in (Dr if H is Hr else Dh)];print('==',pn,len(ds))
    for a,b in(('apex_edge','edge_gate_only'),('apex_edge','edge_gate_trail'),('A|full|spot_pb45','spot_pb45'),('A|clock30|spot_pb45','spot_pb45'),('B|bracket|spot_dual','spot_dual'),('B|bracket|spot_dc12_t12','spot_dc12_t12')):
        m=match(H,ds,a,b);pr(a+' v '+b,m,ds);
        if a=='apex_edge': pr('      expiry only',m[m.exp],ds);pr('      other days',m[~m.exp],ds)
    x=H['edge_bracket_only'];x=x[x.day.isin(ds)&x['gt'].notna()];x=x.assign(g=pd.cut(x['gt'],[-1,.15,.25,.35,.5,.7,1,99]))
    for e in(True,False): print('   gate reading, ungated buys,','expiry' if e else 'other',{str(k):(int(v['size']),round(v['mean'],2)) for k,v in x[x.exp==e].groupby('g',observed=True).cost.agg(['size','mean']).iterrows()})
    k=x[x['gt']>=.5];r=np.array([x.cost.sample(len(k),random_state=j).mean() for j in range(1000)]);print(f"   gate 0.5 keeps {len(k)} of {len(x)}: avg {k.cost.mean():+.2f}, refused {x[x['gt']<.5].cost.mean():+.2f}; same number kept at random reaches that {np.mean(r>=k.cost.mean())*100:.0f} % of the time")
    r=H['R|bracket'];r=r[r.day.isin(ds)&r['gt'].notna()];print(f"   random buys: gate>=0.5 {r[r['gt']>=.5].cost.mean():+.2f} ({(r['gt']>=.5).sum()}), under {r[r['gt']<.5].cost.mean():+.2f} ({(r['gt']<.5).sum()})")
if Dh:
    for b in('apex_edge','edge_gate_only','edge_bracket_only','spot_pb45','A|full|spot_pb45'):
        x=Hh[b];s=x.groupby('day').cost.agg(['sum','size']).reindex(Dh).fillna(0).values;w=[(s[j:j+30,0].sum()/max(1,s[j:j+30,1].sum())) for j in range(len(s)-29)];t=[s[j:j+30,0].sum() for j in range(len(s)-29)]
        print(b,'30-session stretches: best avg %+.2f, middle %+.2f, worst %+.2f; at or above +3.4: %d of %d; best sum %+.0f'%(max(w),np.median(w),min(w),sum(v>=3.4 for v in w),len(w),max(t)))
        q=x.assign(q=x.day.str[:7]).groupby(x.day.str[:4]+'H'+np.where(x.day.str[5:7].astype(int)<=6,'1','2')).cost.agg(['size','mean']).round(2);print('    by half year',q.to_dict('index'))
