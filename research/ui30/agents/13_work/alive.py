# how often this stretch had something true to show: spacing of publications (source stale >4.5 s), blackout guards, held time
import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30));T=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
for day in('2026-12-23','2026-12-24'):
    at=[];g=collections.Counter();held=hg=0;hs=0;prev=None;gap=[];gaps=0;frz=0;why=collections.Counter()
    for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8'):
        r=json.loads(l);a=r['at'];tr=bool(r.get('trade'))
        if prev:
            d=a-prev[0]
            if d>4.5:
                gaps+=1;frz+=d-4.5;gap.append((T(prev[0]),round(d,1),prev[1]))
        prev=(a,tr);at.append(a)
        gd=str(r.get('guard') or '')
        k='blackout' if gd else 'ok'
        g[k]+=1
        if tr:
            held+=1;hg+=bool(gd)
            bs=(r.get('heldExit')or{}).get('bidSweep'); hs+=bs is not None
        if r['halted'] and not gd: why[(r['recovery'].get('why'),r.get('controller'),tr)]+=1
    print(day,'records',len(at),dict(g),'| held',held,'held in blackout',hg,'held with full-size bid',hs,'| gaps>4.5s',gaps,'frozen s',round(frz),sorted(gap,key=lambda x:-x[1])[:8]);print('  halted without guard',why.most_common(5))
p=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf8'));b=p.get('books') or p
for d in('2026-12-23','2026-12-24'):
    q=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf8'));q=(q.get('books') or q)['conductor']
    print(d,[(t['time_in'],t['time_out'],t['src'],round(t['hold_s']),t['ret_pct'],t['pnl_rs'],t.get('net_rs'),t.get('exit_plan'),(t.get('conviction')or{}).get('chips_checked',{}).get('chips'),((t.get('conviction')or{}).get('reach')or{}).get('minutes')) for t in q['trades']],q['capital'])
