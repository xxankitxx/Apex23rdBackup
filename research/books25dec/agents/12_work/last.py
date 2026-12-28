import json,re,numpy as np,pandas as pd
Q=pd.read_pickle('stops3.pkl');x=Q[Q.cross.isna()];y=Q[~Q.cross.isna()&(Q.basis=='last')]
for n,g in(('instant touch only',x),('other last-price stops',y),('back over by 1 pt in 3 s',Q[Q.rec1pt])): print(n,len(g),g.day.nunique(),'trigger %.2f sold at bid %.2f, 1 min %.2f 5 min %.2f 10 min %.2f; back above the buy price within 10 min %.0f%%; under limit by 5 more pts %.0f%%'%(g.trig.mean(),g.book_bid.mean(),g.b60.mean(),g.b300.mean(),g.b600.mean(),(g.mx600>0).mean()*100,(g.mn600<-g.lim-5).mean()*100))
print('max spread at any stop',Q.sp0.max().round(2),'spread>1%:',(Q.sp0>1).sum())
print('overshoot over 1 / 2 / 5 pts',(-Q.fill-Q.lim>1).sum(),(-Q.fill-Q.lim>2).sum(),(-Q.fill-Q.lim>5).sum(),'sum of all overshoot',(-Q.fill-Q.lim).sum().round(0),'gap',(-Q.p_cross-Q.lim).sum().round(0),'wait sum',(Q.trig-Q.fill).sum().round(1),'worst waits',(Q.trig-Q.fill).nlargest(5).round(1).tolist(),'best',(Q.trig-Q.fill).nsmallest(5).round(1).tolist())
c=Q[Q.fam.str.startswith('Leader')&(Q.dte_in==0)];w=(c.trig-c.fill);print('Leader expiry wait sum',w.sum().round(1),'without 5 worst',(w.sum()-w.nlargest(5).sum()).round(1))
R=pd.read_pickle('r1.pkl');o=[]
for f,g in R.groupby('fam'):
    g=g.drop_duplicates(['day','key','ti','to']);u=g[g.own<-12];o.append(dict(fam=f,trades=len(g),under12=len(u),days=u.day.nunique(),expiry=int(u.exp.sum()),sum_net=u.own.sum(),beyond=(u.own+12).sum(),was5=(u.best>=5).sum(),was10=(u.best>=10).sum()))
print(pd.DataFrame(o).round(0).to_string());g=R[R.own<-12].drop_duplicates(['day','key','ti','to']);print('all',len(g),g.day.nunique(),(g.own+12).sum(),g.exp.sum())
T={json.loads(l)['day']:json.loads(l) for l in open('two.jsonl')}
P=R[R.book=='spot_pb45']
for d in('2026-10-19','2026-10-21','2026-10-22','2026-10-23','2026-10-26','2026-11-06'):
    if d in T: print(d,'rebuilt',[(x['rr'],x['K'],x['e'],x['r']['0'][1],x['r']['10'][1]) for x in T[d]['tr']],'record',[(r.key[-8:],r.entry,round(r.ret_pct,1),round(r.l10+.51,1)) for r in P[P.day==d].itertuples()])
