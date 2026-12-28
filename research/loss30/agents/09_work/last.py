import sys,pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
A='D:/ApexOptions/research/loss30/agents/09_work/'; Y=pd.read_pickle(A+'feat.pkl'); Y['cap']=(Y.ask/Y.trigger_ltp-1)*100; Y['exp']=Y.day==Y.expiry; P=Y[(Y.book!='random_entry')&(Y.period=='last30')]; U=P.drop_duplicates('trade')
s=U[U.how=='STRAIGHT']; l=U[U.cost<=0]; w=U[U.cost>0]
print('distinct',len(U),'lost',len(l),'straight',len(s),'days with a straight loser',s.day.nunique(),'sum',s.cost.sum().round(0),'losers sum',l.cost.sum().round(0),'winners sum',w.cost.sum().round(0))
for nm,q in (('straight',s),('other losers',l[l.how!='STRAIGHT']),('winners',w)):
    print(nm,len(q),'| Nifty against at 60 s >=5 pts',(q.na60<=-5).sum(),'any against',(q.na60<0).sum(),'| -5% in first 60 s',(q.oa60<=-5).sum(),'| Nifty part mean',q.part_nifty.mean().round(1),'rest',q.part_rest.mean().round(1),'cost',(q.cost-q.before_cost).mean().round(2),'| Nifty against or flat at sale',(q.nz<=0).sum(),'| up again 10 %+ after sale',(q.after10>=10).sum())
print('checks: refused straight/other losers/winners, avg refused')
C=dict(panic1=U.expl60>1,panic2=U.expl60>2,panic3=U.expl60>3,cap03=U.cap>.3,cap06=U.cap>.6,cap1=U.cap>1,near_high=U.pos10>=.99,prem60_8=U.prem60>8,iv05=U.iv_rise>.05,run40=U.run15>40)
for k,m in C.items():
    q=U[m]; print(f"{k:10} {len(q):4} on {q.day.nunique():2}d straight {(q.how=='STRAIGHT').sum():3} other {((q.cost<=0)&(q.how!='STRAIGHT')).sum():3} winners {(q.cost>0).sum():3} avg {q.cost.mean():+.2f} | normal {q[~q.exp].cost.mean():+.2f} ({(~q.exp).sum()}) expiry {q[q.exp].cost.mean():+.2f} ({q.exp.sum()})")
q=U[U.expl60>2]; d=q.groupby('day').cost.agg(['sum','size']); r=np.random.default_rng(1); g=d.values; m=g[r.integers(0,len(g),(4000,len(g)))].sum(1); m=m[:,0]/m[:,1]; print('panic2 range',np.percentile(m,[5,95]).round(2),'without its worst day',((q.cost.sum()-d['sum'].min())/(len(q)-d.loc[d['sum'].idxmin(),'size'])).round(2),'worst days',d.nsmallest(3,'sum').to_dict())
v=U.cost.values; rr=[v[r.choice(len(v),len(q),replace=False)].mean() for _ in range(4000)]; print('random same number as bad',np.mean(np.array(rr)<=q.cost.mean()))
xx=[]; 
for dd,gq in U.groupby('day'): xx.append((gq.cost.values,int((gq.expl60>2).sum())))
rr=[sum(c[r.choice(len(c),n,replace=False)].sum() for c,n in xx if n)/len(q) for _ in range(2000)]; print('random, same number on the same days: mean',np.mean(rr).round(2),'as bad',np.mean(np.array(rr)<=q.cost.mean()))
ad=U[U.book=='adv_expand']; q=ad[ad.expl60>2]; print('adv worst day effect',q.groupby('day').cost.sum().nsmallest(4).round(0).to_dict(),'exp split',q.groupby('exp').cost.agg(['size','mean']).round(2).to_dict())
T=pd.read_pickle(A+'w/two.pkl'); used=pickle.load(open(A+'w/used.pkl','rb')); sys.path.insert(0,A); from lib09 import Mins
import glob,datetime
ex={d:str(np.load(__import__('lib09').C09+f'/{d}.npz')['exp'])==d for d in T.day.unique()}; T['exp']=T.day.map(ex)
for b in ('rnd','sq','rv','nb','ch'):
    for z in (False,True):
        t=T[(T.b==b)&(T.exp==z)]
        if len(t)<50: continue
        print('2y',b,'expiry' if z else 'normal',' | '.join(f"[{a},{c}] {len(q)} {q.cost.mean():+.2f}" for a,c in ((-99,-2),(-2,-1),(-1,0),(0,1),(1,2),(2,3),(3,999)) for q in [t[(t.x>a)&(t.x<=c)]]))
C_=['idea','setting','book','day','old_day_pct','new_day_pct','changed_trades']
R=pd.DataFrame(pickle.load(open(A+'rows1.pkl','rb')),columns=C_); R2=pd.DataFrame(pickle.load(open(A+'w/rows_fin_tape.pkl','rb')),columns=C_); R=pd.concat([R[(R.old_day_pct!=0)|(R.changed_trades>0)],R2]); R.to_csv(A+'rules.csv',index=False)
Z=pd.concat([pd.DataFrame(pickle.load(open(A+'w/rows_two.pkl','rb')),columns=C_).assign(book=lambda q:q.book+' (rebuilt)'),pd.DataFrame(pickle.load(open(A+'w/rows_fin_bench.pkl','rb')),columns=C_)]); Z.to_csv(A+'rules_two_years.csv',index=False)
print(R.groupby('idea').setting.nunique(),len(R),len(Z)); g=P.groupby('book'); print(pd.DataFrame(dict(trades=g.size(),lost=g.cost.apply(lambda x:(x<=0).sum()),straight=g.how.apply(lambda x:(x=='STRAIGHT').sum()),gave_back=g.apply(lambda q:((q.cost<=0)&(q.peak_bid>=5)).sum()),dear_lost=g.apply(lambda q:((q.cost<=0)&q.dear).sum()),dear=g.dear.sum(),losing_days=g.apply(lambda q:(q.groupby('day').cost.apply(lambda v:((1+v/100).prod()-1))<=0).sum()),days=g.day.nunique(),cap03=g.cap.apply(lambda x:(x>.3).sum()),panic2=g.expl60.apply(lambda x:(x>2).sum()))).to_string())
