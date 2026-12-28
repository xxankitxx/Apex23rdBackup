# Where the ledger of forecasts is silent inside the four tape windows, what the guard said then (evidence: halted), and what the live page had for the held contract.
import json,re,sys
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R='D:/ApexOptions/';D='2026-12-24';ep=lambda h:datetime.fromisoformat(f'{D}T{h}+05:30').timestamp();clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
led=sorted({round(json.loads(l)['issued_t']) for l in open(R+f'data/paper/forecasts_{D}.jsonl',encoding='utf-8') if '"sample"' in l})
for n,a,b in (('apex','09:25:00','09:48:00'),('orb','09:47:00','10:29:00'),('loss','11:03:00','11:13:00'),('ce','11:52:00','12:18:00')):
    x=[t for t in led if ep(a)-60<=t<=ep(b)]
    g=[(clock(p),clock(q),q-p) for p,q in zip(x,x[1:]) if q-p>16]
    print(n,len(x),'sample seconds; gaps over 16 s:',g)
P=json.load(open(R+f'data/paper/{D}.json',encoding='utf-8'))
t=[(clock(q['t_in']),clock(q['t_out']) if q.get('t_out') else None,q['rr'],round(q['t_in']%1,2)) for q in P['p02_top1']['trades'] if ep('09:45:00')<=q['t_in']<=ep('10:05:00')]
print('p02_top1',t)
