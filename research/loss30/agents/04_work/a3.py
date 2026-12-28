import sys,json,pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd
W='D:/ApexOptions/research/loss30/agents/04_work/'; B=L.B; f=pd.read_pickle(W+'fam.pkl'); u=f[f.period=='last30'].sort_values('o').drop_duplicates('buy').sort_values('t_in')
from collections import defaultdict
tp=pickle.load(open(W+'tape.pkl','rb')); T=[o for o in tp if o['kind']=='fam']
# 1 first minute after the buy
R=[]
for o in T:
    if o['day'] not in L.L30: continue
    sp=pd.Series(B.day(o['day']).spot).replace(0,np.nan).ffill().to_numpy(); i,d=o['i'],o['d']; g=lambda n:(sp[i+1:i+n+1]-sp[i])*d
    lost=lambda n:o['zero'] and o['L0'] is not None and ((sp[i+1:i+n+1]-o['L0'])*d<=-3).any()
    R.append(dict(day=o['day'],zero=o['zero'],net=o['v']['LT:base'][0],in15=(sp[i-15]-sp[i])*d,worst60=g(60).min(),best60=g(60).max(),l30=lost(30),l60=lost(60),i=i))
R=pd.DataFrame(R); m=u.assign(i=[B.day(a).sec(b) for a,b in zip(u.day,u.t_in)])[['day','i','how']]; R=R.merge(m.drop_duplicates(['day','i']),on=['day','i'],how='left'); R['g']=np.where(R.net>0,'won',np.where(R.how=='STRAIGHT','straight','other loser'))
print(R.groupby(['zero','g'])[['in15','worst60','best60','l30','l60','net']].agg('mean').round(2).assign(n=R.groupby(['zero','g']).size()))
print('expiry: level lost by 3 within 60 s:',R[R.zero].groupby('l60').net.agg(['size','mean',lambda v:(v<=0).sum()]).round(2).values.tolist())
# 2 price paid against signal
for nm,x in(('all',u),('expiry',u[u.dte==0]),('other',u[u.dte>0])):
    print(nm,len(x),'slip mean',round(x.slip_pct.mean(),2),'median',round(x.slip_pct.median(),2))
    for a,b in((-99,-1),(-1,0),(0,1),(1,2),(2,99)): y=x[(x.slip_pct>a)&(x.slip_pct<=b)]; print('  ',a,b,len(y),'lost',(y.cost<=0).sum(),'avg',round(y.cost.mean(),2),'days',y.day.nunique())
print(u.nlargest(12,'slip_pct')[['day','rr','strike','time' if 'time' in u else 'minute','trigger_ltp','ask','fill_delay','slip_pct','cost','how']])
x=u[u.dte==0]; print('dear 10-min avg >=20 %:',x[x.vs_avg10>=20].cost.agg(['size','mean']).tolist(),(x[x.vs_avg10>=20].cost<=0).sum(),x[x.vs_avg10>=20].groupby('day').cost.agg(['size','sum']).round(1).T.to_dict()); print(x[x.vs_avg10>=20].nlargest(7,'cost')[['day','rr','strike','minute','ask','vs_avg10','cost']])
# 3 the mirror of idea 4: only when call+put is dearer than its own 10-min average
T2=[]
for l in open(W+'two.jsonl'):
    j=json.loads(l); T2+=[dict(t,day=j['day']) for t in j['tr']]
def S(x,t):
    q=pd.DataFrame([(o['day'],o['v']['LT:base'][0],o['v']['RG:base'][0]) for o in x],columns=['day','lt','rg']); 
    if not len(q): return print(t,0)
    r=np.random.default_rng(1); g=[v['lt'].values for _,v in q.groupby('day')]; b=[np.concatenate([g[k] for k in r.integers(0,len(g),len(g))]).mean() for _ in range(1500)]; dd=q.groupby('day')['lt'].sum()
    print(f"{t:34s} n {len(q)} days {q.day.nunique()} lost {(q["lt"]<=0).sum()} LT {q['lt'].mean():+.2f} ({np.percentile(b,5):+.2f}..{np.percentile(b,95):+.2f}) RG {q.rg.mean():+.2f} without best day {(q['lt'].sum()-dd.max())/len(q):+.2f} without best 5 trades {q['lt'].sort_values()[:-5].mean():+.2f}")
ok=lambda o:o['f']['strad'] is not None and o['f']['strad']==o['f']['strad']
Z30=[o for o in T if o['zero'] and o['day'] in L.L30]; Z16=[o for o in T if o['zero'] and o['day'] in L.E16]; Zt=[o for o in T2 if o['zero']]; mid=sorted({o['day'] for o in Zt})[50]
for nm,Zs in(('30',Z30),('early16',Z16),('two years',Zt),('  first half',[o for o in Zt if o['day']<mid]),('  second half',[o for o in Zt if o['day']>=mid]),('  odd',[o for o in Zt if int(o['day'][-2:])%2]),('  even',[o for o in Zt if int(o['day'][-2:])%2==0])):
    for lo,hi in((-99,0),(0,2),(2,4),(4,8),(8,99),(4,99)): S([o for o in Zs if ok(o) and lo<=o['f']['strad']<hi],f'{nm} straddle {lo}..{hi}')
print('missing straddle 30:',sum(not ok(o) for o in Z30),len(Z30))
# idea 1 at 6 points: random drop control two years / 30: what the drops alone do
for nm,Zs in(('30',Z30),('two',Zt)):
  for X in(2,4,6):
    y=[(o['v']['LT:base'][0],o['v'].get(f'LT:1/{X}',0)) for o in Zs]; y=[a for a in y if a[1]!=0]; k=[a for a in y if a[1] is not None]; r=[a for a in y if a[1] is None]; print(nm,'held',X,'kept',len(k),'same trades bought at once',round(np.mean([a[0] for a in k]),2),'bought after the turn',round(np.mean([a[1][0] for a in k]),2),'| refused',len(r),round(np.mean([a[0] for a in r] or [0]),2),'winners refused',sum(a[0]>0 for a in r))
