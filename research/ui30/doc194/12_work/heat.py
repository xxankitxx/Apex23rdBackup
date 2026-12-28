import json,csv
from collections import defaultdict
base='data/evidence/2026-12-%s.jsonl'
obs=defaultdict(list)
for r in csv.DictReader(open('docs/194_OBSERVER_WINDOWS_25DEC.csv',encoding='utf-8-sig')): obs[r['session'],r['open_ist']].append(r)
for d in ('23','24'):
    tr=list(csv.DictReader(open(f'data/paper/trades_2026-12-{d}.csv',encoding='utf-8')))
    rows=[]
    for l in open(base%d,encoding='utf-8'):
        if '"trade": null' in l or '"trade":null' in l: continue
        r=json.loads(l)
        if r.get('trade'): rows.append(r)
    if d=='23': print(json.dumps(rows[8].get('heldExit')),json.dumps(rows[8].get('prices'))[:300])
    for t in tr:
        rr=[r for r in rows if r['contract'][0]==float(t['strike']) and r['contract'][1]==t['rr'] and r['trade']]
        import datetime as D
        h,m,s=map(int,t['time_in'].split(':'))
        t0=D.datetime(2026,12,int(d),h,m,s,tzinfo=D.timezone(D.timedelta(hours=5.5))).timestamp()
        rr=[r for r in rr if abs(r['trade'][1]-t0)<2]
        if not rr: print('none',t['time_in']); continue
        tin=rr[0]['trade'][1]; hold=float(t['hold_s'])
        q=int(t['qty'])
        good=[];raw=0
        for r in rr:
            h=r.get('heldExit') or {}
            if h.get('netRs') is None or not h.get('bidSweep'): continue
            raw+=1
            at=r['at']
            if not(h['quoteAt'] and h['depthAt'] and tin<=h['quoteAt']<=at and tin<=h['depthAt']<=at): continue
            if h['units']!=q or r['received']>h['validUntil'] or at>=tin+hold: continue
            good.append((at-tin,h['netRs'],h['bidSweep']))
        neg=[g for g in good if g[1]<0]
        gaps=[b[0]-a[0] for a,b in zip(good,good[1:])]
        o=obs['2026-12-'+d,t['time_in']]
        ov=[float(x['observer_net_rs']) for x in o]
        paid=float(t['fill_entry'])
        print(d,t['time_in'],'rows',len(rr),'raw',raw,'good',len(good),'neg',len(neg),'first',good[0],'firstneg',neg[0] if neg else None,'worst',min(good,key=lambda g:g[1]),'best',max(good,key=lambda g:g[1]),'gap',round(max(gaps),1),'last',good[-1],'| doc n',len(o),min(ov),max(ov),'diff',max((abs(a[1]-b) for a,b in zip(good,ov)),default=None) )
