import sys,json,os; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
F=L.facts(); print(F.dtypes.to_string()); print(F.groupby('period').size())
D=L.B.day('2026-12-22'); print(len(D.keys),[k for k in D.keys if 'OPT' not in k],D.base)
for d in ('2026-10-28','2026-11-06','2026-11-11','2026-12-23'):
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b); t=b['apex_edge']['trades'][0]; print(d,{k:(v if not isinstance(v,dict) else '{'+','.join(list(v)[:40])+'}') for k,v in t.items()} if d in('2026-10-28','2026-12-23') else {k:t.get(k) for k in('signal','signal_trig','trigger_ts','t_in')})
print([ (r['a'],r['z'],r.get('strike'),r['cost']) for r in L.legs('orb_right','2026-12-22')])
