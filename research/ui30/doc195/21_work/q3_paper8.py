"""8 December and every other day: gap between the future and the index, and what volatility and delta the engine itself wrote on its purchases."""
import json,glob,os
d='2026-12-08';P=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf8'));B=P.get('books',P);seen={}
for k,b in B.items():
    for t in (b.get('trades') or []) if isinstance(b,dict) else []:
        seen.setdefault((round(t['t_in']),t['key']),(t['time_in'],t['strike'],t['rr'],t['expiry'],t.get('entry'),t.get('iv_in'),t.get('delta_in'),t.get('fut_in'),t.get('spot_in'),k))
r=sorted(seen.values());print(len(r),'different purchases on',d)
last=None
for x in r:
    h=x[0][:4]
    if h!=last:print(*x);last=h
