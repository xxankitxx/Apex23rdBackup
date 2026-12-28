# council positions open across an engine restart: what the restart forgot
import sys,json,glob,os; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
x=pd.read_pickle('raw.pkl'); x=x[x.t_out.notna()&x.day.isin(B.days())&~x.book.str.startswith(('conductor','trial_'))]
n=0
for p in sorted(glob.glob('D:/ApexOptions/data/paper/events_2026-??-??.jsonl')):
    d=os.path.basename(p)[7:17]
    for l in open(p,encoding='utf-8'):
        if '"SYSTEM"' not in l or 'champion' not in l: continue
        e=json.loads(l)
        if not '09:16:00'<e['t']<'15:30:00': continue
        q=x[(x.day==d)&(x.t_in<e['mkt_t'])&(x.t_out>e['mkt_t'])]
        c=q[q.peak_bid.notna()]; print(d,e['t'],'restart; books holding',len(q),'council',len(c),c.drop_duplicates(['key','t_in'])[['book','key','t_in','reason','ret_pct']].values.tolist()[:6]); n+=len(c)
print(n)
D=B.day('2026-12-24'); r=x[(x.day=='2026-12-24')&(x.book=='ch_break')&(x.key.str.endswith('25350|CE'))&x.reason.str.contains('BE_LOCK')].iloc[0]
k=D.ix[r.key]; i=D.sec(r.t_in); print(r.entry,r.exit,r.t_in); 
for s in(2790,2851,2852,2853,2900,4808): print(s,pd.Timestamp(D.base+i+s+19800,unit='s').strftime('%H:%M:%S'),'bid',D.bid[k,i+s],round((D.bid[k,i+s]/r.entry-1)*100,2),'spot',D.spot[i+s])
f=pd.read_pickle('fwd.pkl'); print(f[(f.day=='2026-12-24')&(f.book=='ch_break')].to_string())
