"""23 Dec only: the observer's six-row balance at the entry of every live book trade, from data/evidence/2026-12-23.jsonl (written live)."""
import json,pickle
import numpy as np
D='D:/ApexOptions/research/live23dec/L/'
rows=[];st={}
for l in open('D:/ApexOptions/data/evidence/2026-12-23.jsonl',encoding='utf-8'):
    d=json.loads(l)
    if d.get('reading'): rows.append((d['at'],d['contract'][0],d['contract'][1],d['reading'][0],d['reading'][1],(d.get('other') or {}).get('contract'),(d.get('other') or {}).get('reading')))
    for i,s in d.get('stages') or []: st[json.dumps(i)]={k:(v.get('net'),v.get('coverage'),v.get('call'),v.get('at')) for k,v in s.items() if isinstance(v,dict)}
print(len(rows),'rows');[print(k,v) for k,v in st.items()]
at=np.array([r[0] for r in rows]);o=[]
for t in pickle.load(open(D+'slim.pkl','rb')):
    if t['day']!='2026-12-23' or t['book'].startswith(('conductor','trial')):continue
    i=np.searchsorted(at,t['t_in'])-1
    if i<0 or t['t_in']-at[i]>5: continue
    a,k,s,n,c,oc,orr=rows[i]
    if s!=t['rr']:
        if not oc or oc[1]!=t['rr'] or not orr: continue
        k,n,c=oc[0],orr[0],orr[1]
    if n is None or not c or c<25: continue
    o.append((100*n/c,t['ret_pct'],t['book'],k==t['strike'],int(t['t_in']//60),t['key']))
    if t['book'] in('apex_edge','spot_orb45','noise_brk'): print(t['book'],t['key'],round(100*n/c),t['ret_pct'])
g={}
for x in o:g.setdefault((x[4],x[5]),[]).append(x)
x=np.array([[np.mean([z[0] for z in v]),np.mean([z[1] for z in v])] for v in g.values()])
print(len(o),'trades',len(x),'distinct')
for a,b,nm in((-999,-20,'against'),(-20,20,'mixed'),(20,999,'for')):
    m=(x[:,0]>a)&(x[:,0]<=b);print(nm,m.sum(),(x[m,1]>0).mean()*100,x[m,1].mean())
