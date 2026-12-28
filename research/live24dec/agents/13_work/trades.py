"""All live trades of c20_9y and ts_c20_9y from data/paper/YYYY-MM-DD.json (their own shadow records). Gross %, and net of 0.51 % (the bench's cost)."""
import json,glob,os,statistics as st,pickle
C=.51; EXPD=set(); T={'c20_9y':[], 'ts_c20_9y':[]}; seen={}
for f in sorted(glob.glob('D:/ApexOptions/data/paper/2026-1?-??.json')):
    day=os.path.basename(f)[:10]; d=json.load(open(f,encoding='utf8'))
    for b in T:
        x=d.get(b)
        if x is None: continue
        if x.get('day')!=day: print('SKIP day mismatch',b,day,x.get('day')); continue
        seen.setdefault(b,[]).append(day)
        for t in x['trades']:
            e=t['entry']; r=dict(day=day,b=b,tin=t['time_in'],tout=t.get('time_out'),side=t['rr'],k=t['strike'],e=e,x=t.get('exit'),ret=t.get('ret_pct'),
              pk=100*((t.get('peak_bid') or e)/e-1),pk2=100*((t.get('best_prem') or e)/e-1),low=100*(t.get('worst_pts') or 0)/e,hold=t.get('hold_s'),why=t.get('reason'),w=t.get('why'),
              exp=(t.get('expiry')==day),dte=t.get('dte_in'),t0=t['t_in'],t1=t.get('t_out'),pts=t.get('peak_t'),expiry=t.get('expiry'),rs=t.get('pnl_rs'),fc=t.get('fc'),wt=t.get('weather_trig'),spot=t.get('spot_in'),et=t.get('edge_trig'),delta=t.get('delta_in'))
            T[b].append(r)
pickle.dump((T,seen),open('D:/ApexOptions/research/live24dec/agents/13_work/t.pkl','wb'))
def S(n,v):
    if not v: print(n,'none'); return
    g=[t['ret'] for t in v]; l=[x-C for x in g]; L=[x for x in l if x<0]; W=[x for x in l if x>=0]
    print(f"{n:38s} n {len(l):3d} days {len(set(t['day'] for t in v)):2d} lost {len(L):3d} | loss avg {st.mean(L) if L else 0:+.1f} win avg {st.mean(W) if W else 0:+.1f} | mean {st.mean(l):+.2f} gross {st.mean(g):+.2f} sum {sum(l):+.1f} ex best3 {sum(sorted(l)[:-3]):+.1f}")
for b,v in T.items():
    print('\n=====',b,'days recorded',len(seen[b]),seen[b][0],seen[b][-1],'open/no exit',sum(t['ret'] is None for t in v)); v=[t for t in v if t['ret'] is not None]
    S('all',v); S('expiry',[t for t in v if t['exp']]); S('other',[t for t in v if not t['exp']])
    for a,z in (('2026-10','2026-11-09'),('2026-11-09','2026-12-02'),('2026-12-02','2027')): S('from '+a+' to '+z,[t for t in v if a<=t['day']<z])
    for a in sorted({(t['exp'],t['why']) for t in v},key=str): S(('exp ' if a[0] else 'oth ')+str(a[1]),[t for t in v if (t['exp'],t['why'])==a])
    for typ in sorted({' '.join((t['w'] or '').split()[:3]) for t in v}): S('entry '+typ,[t for t in v if ' '.join((t['w'] or '').split()[:3])==typ])
    for s in ('CE','PE'): S(s,[t for t in v if t['side']==s])
    L=[t for t in v if t['ret']-C<0]; W=[t for t in v if t['ret']-C>=0]
    for n,q in (('losers',L),('winners',W)):
        print(n,'median best profit %+.1f, median lowest %.1f, median hold %.1f min'%(st.median(t['pk'] for t in q),st.median(t['low'] for t in q),st.median(t['hold'] for t in q)/60),
          '| best <3%%: %d, 3-8: %d, 8-15: %d, 15+: %d'%tuple(sum(a<=t['pk']<z for t in q) for a,z in((-99,3),(3,8),(8,15),(15,999))),
          '| lowest above -5: %d, -5..-8: %d, -8..-10: %d, -10..-15: %d, -15 or worse: %d'%tuple(sum(z<t['low']<=a for t in q) for a,z in((99,-5),(-5,-8),(-8,-10),(-10,-15),(-15,-99))))
A=set((t['day'],t['tin'],t['k'],t['side']) for t in T['c20_9y']); B={(t['day'],t['tin'],t['k'],t['side']):t for t in T['ts_c20_9y']}
cy={(t['day'],t['tin'],t['k'],t['side']):t for t in T['c20_9y']}; common=set(seen['ts_c20_9y'])&set(seen['c20_9y']); 
k=[q for q in B if q in cy]; dif=[q for q in k if abs(B[q]['ret']-cy[q]['ret'])>.05]
print('\nTWINS common days',len(common),'ts trades',len(B),'same entry',len(k),'different result',len(dif)); S('ts common',[t for t in T['ts_c20_9y'] if t['day'] in common]); S('c20 common',[t for t in T['c20_9y'] if t['day'] in common])
for q in sorted(dif): print(q,'c20 %+.1f %s | ts %+.1f %s'%(cy[q]['ret'],cy[q]['why'],B[q]['ret'],B[q]['why']))
print('only ts',[(q[:3],round(B[q]['ret'],1)) for q in sorted(B) if q not in cy]); print('only c20',[(q[:3],round(cy[q]['ret'],1)) for q in sorted(cy) if q not in B and q[0] in common])
print('\nlast 60 of ts'); 
for t in T['ts_c20_9y'][-60:]: print(t['day'],'E' if t['exp'] else ' ',t['tin'],t['side'],t['k'],t['e'],t['x'],'%+.1f'%t['ret'],'pk %+.1f low %.1f'%(t['pk'],t['low']),'%.0fm'%(t['hold']/60),t['why'],t['w'])
