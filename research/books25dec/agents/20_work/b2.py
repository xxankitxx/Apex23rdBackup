import json,glob,statistics as st,os
for d in('2026-12-21','2026-12-22','2026-12-23','2026-12-24'):
    f=[f'D:/ApexOptions/data/paper/{d}.json']
    if not f: print('no file',d); continue
    J=json.load(open(f[0],encoding='utf-8')); B=J.get('books',J); w={};c={}
    for n,b in (B.items() if isinstance(B,dict) else [(x.get('name'),x) for x in B]):
        if not isinstance(b,dict) or 'conductor' in str(n) or 'trial' in str(n): continue
        for t in b.get('trades') or []:
            if t.get('fill_delay_s') is not None: (c if (t.get('ep_type') in('COUNCIL','RE-ENTRY')) else w)[(t['strike'],t['rr'],round(t['t_in'],1))]=t['fill_delay_s']
    a=list(w.values())+list(c.values()); print('05',d,len(a),'typical buy wait',st.median(a),'council',st.median(c.values()) if c else None)
