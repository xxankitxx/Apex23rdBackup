import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np, json, glob, collections
x=pd.read_pickle('raw.pkl'); x=x[x.t_out.notna()&x.book.isin(['conductor','conductor_y23','conductor_s17','conductor_alpha','trial_summit','trial_entry','trial_plan_pressure','conductor_four'])&(x.day>='2026-12-16')]
for r in x.itertuples():
    h=pd.Timestamp(r.t_in+19800,unit='s')
    if h.hour<14: continue
    D=B.day(r.day); k=D.ix.get(r.key); i,j=D.sec(r.t_in),D.sec(r.t_out); v=D.bid[k,i:j+1]/r.entry-1; q=np.flatnonzero((np.arange(len(v))>=300)&(v>=.03))
    print(r.day,r.book,r.src,r.key[-8:],h.strftime('%H:%M:%S'),'held',j-i,'ret',r.ret_pct,r.reason[:40],'| first +3% after 5 min at s',q[:1],'max',round(100*np.nanmax(v),1))
C=collections.Counter()
for p in glob.glob('D:/ApexOptions/data/paper/*_2026-12-2[1-4].jsonl'):
    if not any(n in p for n in('trial_','conductor')): continue
    for l in open(p,encoding='utf-8'):
        if 'opposing_turn' in l or 'pressure' in l and '"ev' in l:
            e=json.loads(l); C[(p.split('\\')[-1][:-6],e.get('event') or e.get('ev'),e.get('losing'),e.get('agreed'))]+=1
print(C)
