# four lights rebuilt from the journal for every held second; how often each colour, and how often they change. Also what the present reason was.
import json,collections as C
for d in ('23','24'):
    L=C.Counter(); cmb=C.Counter(); per={}; seqpend=C.Counter()
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8'):
        r=json.loads(l); v=r.get('votes'); a=v[0] if v else {}
        if not r.get('trade'):
            if a.get('sel_seq'): seqpend[a['sel_seq'],r['reading'][5],r['reading'][3],a.get('fut'),(a.get('fut_pts') or 0)<0,(a.get('opt_pts') or 0)<0]+=1
            continue
        if 'sel_state' not in a: x=('blind',)*4
        else:
            st,cd,w=a['sel_state'],a.get('sel_candles') or '',a.get('sel_wait')
            f15='pass' if '15m' in cd else 'fail' if (a.get('sel_15')==0) else 'wait' if a.get('sel_run') is not None else 'blind'
            fut='blind' if not a.get('fut') else 'pass' if a['fut_pts']>0 else 'fail' if a['fut_pts']<0 else 'wait'
            f5='pass' if '5m ' in cd.replace('15m','') else 'wait'
            f1='pass' if '1m' in cd else 'wait'
            if st=='invalid': f1='fail' if f5=='pass' else f1; 
            x=(f15,fut,f5,f1)
        cmb[x]+=1
        for n,c in zip(('15m','fut','5m','1m'),x): L[n,c]+=1
        p=per.setdefault(tuple(r['trade'][:2]),dict(n=0,chg=0,last=None,seen=C.Counter(),t0=r['at'],t1=0)); p['n']+=1; p['chg']+=p['last'] not in (None,x); p['last']=x; p['seen'][x]+=1; p['t1']=r['at']
    print(d,sorted(L.items())); print(cmb.most_common(8)); print('flat confirmed: (seq,pending,grade,fut,futneg,optneg)',dict(seqpend))
    for t,p in per.items(): print(t[0][-8:],round(p['t1']-p['t0']),'s changes',p['chg'],p['seen'].most_common(3))
