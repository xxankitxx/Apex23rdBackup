from lib29 import *
import tools as L
F=L.facts(); al=list(L.L30); d={k:i for i,k in enumerate(al)}
print('first ten sessions -> last ten, % a trade')
for b in('apex_edge','random_entry','edge_bracket_only','spot_orb45','c20_9y','spot_dc12_t12','sq_expand'):
    q=F[(F.book==b)&F.day.isin(al)]; i=q.day.map(d); print(' ',b,q.cost[i<10].mean().round(2),q.cost[(i>=10)&(i<20)].mean().round(2),q.cost[i>=20].mean().round(2),'trades',(i<10).sum(),(i>=20).sum())
U=F[F.day.isin(al)&~F.book.str.match('conductor|trial_')].drop_duplicates('trade'); i=U.day.map(d); print('  all distinct trades',U.cost[i<10].mean().round(2),U.cost[(i>=10)&(i<20)].mean().round(2),U.cost[i>=20].mean().round(2))
M=pd.read_pickle(H+'M_l30.pkl'); print(sorted(M[M.ag=='18'].idea.unique())); print(M[M.ag=='28'].groupby('idea').setting.unique().to_dict()); print(M[M.ag=='12'].groupby('idea').setting.unique().to_dict()); print(M[M.ag=='11'].groupby('idea').setting.unique().to_dict()); print(M[M.ag=='22'].groupby('idea').setting.unique().to_dict())
r=pd.read_pickle(H+'res.pkl')
q=M[(M.kind=='idea')]; print('idea+setting pairs',q.drop_duplicates(['ag','idea','setting']).shape[0],'usable pairs',M[M.use].drop_duplicates(['ag','idea','setting']).shape[0],'usable without 18',int((M.use&(M.ag!='18')).sum()))
# named candidate from 07 as stated elsewhere: rows
for a,i,s,b in(('07','A','other top20% >=1.36','c20_9y'),('28','B','dearer>0','apex_edge'),('28','A','z<-1.5','apex_edge'),('28','D','ordinary over180>1.4','c20_9y'),('14','8 falling knife back',None,None)):
    for k in('GAIN','MAKES MONEY'):
        x=r[k,'all']; x=x[(x.ag==a)&(x.idea==i)&((x.setting==s)|(s is None))&((x.book==b)|(b is None))]; 
        for t in x.itertuples(): print(k,a,i,t.setting,t.book,'avg %.2f score %.2f alone %.4f one of all %.2f'%(t.avg,t.score,t.p,t.pmax))
