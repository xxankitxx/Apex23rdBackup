import json,sys
sys.stdout.reconfigure(encoding='utf-8')
from datetime import datetime
clk=lambda t: datetime.fromtimestamp(t).strftime('%H:%M:%S') if t else None
for d in ('2026-12-23','2026-12-24'):
    P=json.load(open(f'data/paper/{d}.json',encoding='utf-8'))
    print(d, 'top keys', len(P), [k for k in P if not isinstance(P[k],dict)][:20])
    c=P.get('conductor') or {}
    print(' conductor keys', list(c)[:40])
    for t in c.get('trades',[]):
        print('  ',clk(t.get('t_in')),clk(t.get('t_out')),t.get('src'),t.get('key'),t.get('lots'),t.get('qty'),'entry',t.get('entry'),'fill',t.get('fill_entry'),'exit',t.get('exit'),'fx',t.get('fill_exit'),'net_rs',t.get('net_rs'),'rs',t.get('rs'),'pct',t.get('pct'),t.get('net_pct'),t.get('reason'),t.get('fill_in'),t.get('fill_out'))
    print(' book', {k:v for k,v in c.items() if k!='trades' and not isinstance(v,(list,dict))})
