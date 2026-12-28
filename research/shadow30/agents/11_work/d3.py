import json
d=json.load(open('D:/ApexOptions/data/paper/2026-12-15.json',encoding='utf-8'))
for b in('fade_switch','straddle_spike'):
    x=d[b]; print(b,{k:(type(v).__name__) for k,v in x.items()})
    tr=x.get('trades') or x.get('closed'); 
    t=tr[0]; s=json.dumps(t); print(len(s)); print({k:(v if len(str(v))<90 else str(v)[:90]) for k,v in t.items()})
