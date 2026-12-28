import json
from collections import Counter
from statistics import median
for d in ('23','24'):
    n=0;C=Counter();R=[];P=[];worst=[];trades={}
    lab=Counter();older=[];fe=Counter();sg=Counter()
    prevs=None;sw=0;sp=[];amb=Counter()
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        r=json.loads(l)
        if r['trade'] is None or 'votes' not in r or r['halted']: continue
        s=r['votes'][1] or {}; f=r['votes'][2] or {}
        n+=1
        if s.get('scored'):
            if s['scored']>=45 and s['w_1m']<90: C['>=45 names but <90% weight']+=1
            if s['scored']>=40 and s['w_1m']<80: C['>=40 names but <80% weight']+=1
            u=s['miss_sector_w'] or 0
            if u>=5: C['one sector >=5% missing']+=1
            if u>=9: C['one sector >=9% missing']+=1
            if s['quality']<.75: C['quality<.75']+=1
            if s['quality']<.5: C['quality<.5']+=1
            if s['can_flip']: 
                C['can flip']+=1
                if abs(s['pts'])>=2: C['can flip and |pts|>=2']+=1
            if s['scored']<=10: C['<=10 names']+=1
            if s['src_primary']: P.append(s['src_primary'])
            lab[s['side']+(' +' if s['pts']>0 else ' -')+(' up' if (s['basket_bp'] or 0)>0 else ' down')]+=1
            sp.append(abs(s['pts']))
            t=r['trade'][1]; trades.setdefault(t,[r['contract'],[],[],[],0]); trades[t][1].append(s['scored']);trades[t][2].append(s['w_1m']);trades[t][3].append(s['pts'])
        ec=(f.get('engine_cls') or ' / ').split(' / ')
        x=f.get('own_response')
        if f.get('own_class')=='aggression':
            fe['sell' if x and x<0 else 'buy' if x and x>0 else 'zeroed',ec[0 if x and x<0 else 1]]+=1
            if f.get('rate_older_min_pct') is not None: older.append(f['rate_older_min_pct'])
        q=r['detail'][2]
        if q[1]>0:
            C['queue row live']+=1
            if abs(q[3] or 0)>=5: C['queue |pts|>=5']+=1
            if f.get('resp_unverified_pct')==100 and abs(q[3] or 0)>=2: C['queue wholly unverified and |pts|>=2']+=1
            if f.get('own_class') in('unknown','quiet') : C['queue row live, own unknown/quiet']+=1
        fc=f.get('fut_class')
        if f.get('exit_verdict')=='unknown': C['exit unknown']+=1
    print(d,n,dict(C)); print(' primary names med/max',median(P),max(P),'stock |pts| med',median(sp),max(sp)); print(' dir',lab)
    print(' own aggression (dir, class of shrinking side)',fe.most_common(20))
    print(' older pct n',len(older),'med',median(older),'>=50',sum(o>=50 for o in older),'>=80',sum(o>=80 for o in older))
    for t,(c,a,b,p,_) in trades.items(): print('  ',c,len(a),'names med/min',median(a),min(a),'weight med/min',median(b),min(b),'pts min/max',min(p),max(p))
