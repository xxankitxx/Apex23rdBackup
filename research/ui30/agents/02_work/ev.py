import json,sys,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
N=['avwap','stocks','queue','oi','levels','sellers']
for day in ('2026-12-23','2026-12-24'):
    rows=[json.loads(l) for l in open(f'data/evidence/{day}.jsonl',encoding='utf8')]
    hm=lambda t:datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
    print('=====',day,len(rows),hm(rows[0]['at']),hm(rows[-1]['at']))
    n=len(rows); 
    for name,sel in (('all',rows),('held',[r for r in rows if r['trade']]),('flat',[r for r in rows if not r['trade']]),('flat 0920-1530',[r for r in rows if not r['trade'] and '09:20'<=hm(r['at'])<='15:30'])):
        if not sel: continue
        gaps=[b['at']-a['at'] for a,b in zip(sel,sel[1:])]
        halted=sum(bool(r['halted']) for r in sel)
        scored=sum(r['reading'][2] is not None for r in sel)
        print(name,len(sel),'halted',halted,'scored',scored, 'cov>=75',sum((r['reading'][1] or 0)>=74.995 for r in sel))
        g=collections.Counter()
        for r in sel:
            if r['halted']: g[__import__('re').sub(r'[\d.]+','#',str(r.get('guard')))[:90]]+=1
        print('  guard',g.most_common(12))
        ok=[r for r in sel if not r['halted']]
        for i,k in enumerate(N):
            miss=[r for r in ok if not r['detail'][i][1]]
            print('   ',k,'budget',ok[0]['detail'][i][0] if ok else '', 'missing',len(miss),'of',len(ok),collections.Counter(__import__('re').sub(r'[\d.]+','#',str(r['detail'][i][4]))[:80] for r in miss).most_common(5))
    # halt spells
    spells=[];cur=None
    for r in rows:
        if r['halted']:
            if not cur: cur=[r['at'],r['at'],r.get('guard')]
            cur[1]=r['at']
        elif cur: spells.append(cur);cur=None
    if cur: spells.append(cur)
    print('halt spells',len(spells),'total s',round(sum(b-a for a,b,_ in spells)))
    for a,b,g in sorted(spells,key=lambda s:s[0]-s[1])[:15]: print('  ',hm(a),hm(b),round(b-a),g)
    big=[(hm(a['at']),round(b['at']-a['at'],1)) for a,b in zip(rows,rows[1:]) if b['at']-a['at']>4.5]
    print('record gaps >4.5s',len(big),big[:25])
