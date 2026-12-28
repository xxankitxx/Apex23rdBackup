import json,numpy as np,pandas as pd
x=pd.DataFrame([json.loads(l) for l in open('hist.jsonl')]); rng=np.random.default_rng(2); x['odd']=x.day.str[-2:].astype(int)%2; x['half']=np.where(x.day<'2025-11','first','second')
print(x.day.nunique(),x.groupby(['kind','exp']).size().to_dict()); 
x['x']=np.where(x.exp&(x['d-1']>=.52),x['-1'],x['0'])
r=x[x.kind=='real']; print('base check',(r['0']-r.chk).abs().median())
for kind in('real','rand'):
  for nm,m in(('all',x.exp|True),('expiry',x.exp),('other',~x.exp)):
    for c in['-2','-1','x','1','2']:
        if c=='x' and nm!='expiry': continue
        q=x[(x.kind==kind)&m&x[c].notna()&x['0'].notna()]; z=q[c]-q['0']; G=pd.DataFrame(dict(a=q.day,z=z)).groupby('a').z.agg(['sum','size']).to_numpy(); s=G[rng.integers(0,len(G),(3000,len(G)))].sum(1); s=s[:,0]/s[:,1]
        print(f"{kind} {nm:7}{c:3} n {len(q):5} days {len(G):3} base {q['0'].mean():+.2f} new {q[c].mean():+.2f} chg {z.mean():+.2f} (95 {np.percentile(s,2.5):+.2f} {np.percentile(s,97.5):+.2f}; 99 {np.percentile(s,.5):+.2f} {np.percentile(s,99.5):+.2f}) lost {(q['0']<=0).sum()}->{(q[c]<=0).sum()} W2L {((q['0']>0)&(q[c]<=0)).sum()} L2W {((q['0']<=0)&(q[c]>0)).sum()} odd {z[q.odd==1].mean():+.2f} even {z[q.odd==0].mean():+.2f} 1st {z[q.half=='first'].mean():+.2f} 2nd {z[q.half=='second'].mean():+.2f}")
