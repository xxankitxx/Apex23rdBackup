import pickle,numpy as np,collections as C
X=pickle.load(open('ex.pkl','rb'))
print('13 Nov range book'); [print({k:t.get(k) for k in('time_in','time_out','key','entry','exit','ret_pct','reason','trigger_t','t_in','t_out','why')}) for t in X['2026-11-13']['books']['spot_orb45']['trades']]
for r in ('spot_orb45','t28_fill','t28_fwd'):
    for d,D in X.items():
        T=sorted(D['books'].get(r,{}).get('trades',[]),key=lambda t:t['t_in'])
        for x,y in zip(T,T[1:]):
            if y['trigger_t']-x['t_out']<=0: print(r,d,x['time_in'],x['key'][-8:],x['ret_pct'],x['reason'][:40],'->',y['time_in'],y['key'][-8:],y['ret_pct'],[n for n in D['books'] if n.startswith('conductor') and any(a.get('src')==r and a['t_in']==x['t_in'] for a in D['books'][n]['trades']) and not any(a['t_in']==y['t_in'] for a in D['books'][n]['trades'])][:12])
print('TRUE FILLS'); seen={}
for d in('2026-12-23','2026-12-24'):
    for n,b in X[d]['books'].items():
        if n.startswith(('conductor','trial')):
            for t in b['trades']:
                if t.get('true_fill'): seen.setdefault((d,t['key'],t['t_in'],t['t_out']),(n,t))
B=[];S=[]
for k,(n,t) in sorted(seen.items()):
    b=(t['fill_entry']/t['entry']-1)*100; s=(t['fill_exit']/t['exit']-1)*100; B.append(b);S.append(s)
    print(k[0],n,t['src'],t['time_in'],k[1][-8:],'book',t['entry'],'acct',round(t['fill_entry'],2),f'{b:+.2f}%',t['fill_in'],'| sold book',t['exit'],'acct',round(t['fill_exit'],2),f'{s:+.2f}%',t['fill_out'],'| book ret',t['ret_pct'],'acct net %',round(100*t['net_rs']/(t['qty']*t['fill_entry']),2),'qty',t['qty'])
print('buy dearer mean',np.mean(B).round(3),'sale lower mean',np.mean(S).round(3),len(B),C.Counter(t['fill_in'] for _,t in seen.values()),C.Counter(t['fill_out'] for _,t in seen.values()))
print('TAKEOVERS distinct')
seen={}
for d,D in X.items():
    for n,b in D['books'].items():
        if not n.startswith(('conductor','trial')): continue
        for i,t in enumerate(b['trades']):
            if t.get('takeover'):
                s=next(x for x in D['books'][t['src']]['trades'] if x['t_in']==t['t_in'] and x['key']==t['key']); nx=b['trades'][i+1] if i+1<len(b['trades']) else None
                seen[(d,t['src'],t['key'],round(t['t_in']),round(t['t_out']))]=(t['ret_pct'],s['ret_pct'],nx and nx['ret_pct'],nx and round(nx['t_in']-t['t_out'],1),t['takeover'])
v=list(seen.values()); print(len(v),'days',len({k[0] for k in seen}),'sold at',np.mean([x[0] for x in v]).round(2),'book went on to',np.mean([x[1] for x in v]).round(2),'new trade made',np.mean([x[2]-.51 for x in v if x[2] is not None]).round(2),'new trade starts after s',C.Counter(x[3] for x in v))
