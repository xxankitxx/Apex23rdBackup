import pickle,collections as C,numpy as np,sys
X=pickle.load(open('ex.pkl','rb')); R=pickle.load(open('missed.pkl','rb'))
era=lambda d:'A 9-20Nov' if d<'2026-11-21' else 'B 23Nov-1Dec' if d<'2026-12-02' else 'C 2-15Dec' if d<'2026-12-16' else 'D 16-23Dec' if d<'2026-12-24' else 'E 24Dec'
print('silent/pending/owner rows'); [print(r['day'],r['acct'],r['book'],r['t']['time_in'],r['t']['key'][-8:],r['t']['ret_pct'],r['why'],r['txt'],r['hold']) for r in R if r['why'] in('pending','owner') or (r['why']=='SILENT' and r['acct'] in('conductor_nd','conductor_rg'))]
L=[r for r in R if r['acct']=='conductor']
print('LIVE missed: distinct contract+buy second, not identical to the trade the account took')
for w in('lost_priority','occupied','rule_block'):
    for e in sorted({era(r['day']) for r in L}):
        seen={}
        for r in L:
            if r['why']!=w or era(r['day'])!=e: continue
            t=r['t']; seen.setdefault((r['day'],t['key'],round(t['t_in'],1)),[]).append(t['ret_pct']-.51)
        if not seen: continue
        same=sum(1 for (d,k,ti) in seen if any(a['key']==k and abs(a['t_in']-ti)<=5 for a in X[d]['books']['conductor']['trades']))
        v=np.array([np.mean(x) for x in seen.values()]); print(f"{w:14} {e:13} distinct {len(v):3} (same contract and moment as a taken trade {same}) lost {(v<=0).sum():3} won {(v>0).sum():3} avg {v.mean():+.2f}%")
print('occupied live since 2 Dec, each')
for r in L:
    if r['why']=='occupied' and r['day']>='2026-12-02': print(r['day'],r['book'],r['t'].get('time_in'),r['t']['key'][-8:],'made',r['t']['ret_pct'],'| account held',r['hold'])
print('rule blocks since 16 Dec by text'); g=C.defaultdict(list)
for r in L:
    if r['why']=='rule_block' and r['day']>='2026-12-16': g[r['txt'][:60]].append(r['t']['ret_pct'])
for k,v in sorted(g.items(),key=lambda x:-len(x[1])): print(len(v),'won',sum(x>.51 for x in v),'avg',round(np.mean(v)-.51,2),k)
# releases: was there another book that fired with it and did it fill
print('RELEASES'); n=C.Counter()
for d,D in X.items():
    ev=D['ev'].get('conductor',[])
    for e in ev:
        if e['event']!='release': continue
        t0=e.get('trigger') or next((o['t'] for o in reversed(ev[:ev.index(e)]) if o['event']=='owner'),0); alt=[]
        lp=[x for x in ev if x['event'] in('lost_priority','pending') and abs((x.get('trigger') or x['t'])-t0)<1e-3 or (x['event']=='pending' and t0<=x['t']<=e['t'])]
        for x in lp:
            tr=x.get('trigger') or x['t']
            for t in D['books'].get(x['book'],{}).get('trades',[]):
                if abs(t.get('trigger_t',t['t_in'])-tr)<1e-3: alt.append((x['book'],t['key'][-8:],t['ret_pct']))
        n['release']+=1; n['other book fired']+=bool(lp); n['other filled']+=bool(alt)
        if alt: print(d,e['time'],e['book'],e['why'][:70],alt)
print(n)
# lapsed source orders by source, how many lapses/entries since 11 Nov
