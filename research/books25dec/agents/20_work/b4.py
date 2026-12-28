import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
T=B.trades(); T=T[T.day>='2026-10-21']
for b in('apex_edge','spot_orb45','c20_9y','p05_adaptive','s03_recruit'):
    q=T[T.book==b]; f=lambda c: round(sum(((1+g[c]/100).prod()-1)*100 for _,g in q.groupby('day')))
    print('07 sum of day %',b,f('ret'),f('real_net'))
r=T[T.book=='rev_fbreak']; print('rev_fbreak most trades in a day',r.groupby('day').size().max())
p=T[T.book=='p05_adaptive']; g=p[p.reason.fillna('').str.contains('orecast|FORECAST')]; print('17 forecast sales',len(g),'under 5 s',((g.t_out-g.t_in)<=5).sum(), p.reason.str.split(' ').str[0].value_counts().head(5).to_dict())
a=T[(T.book=='apex_edge')&T.reason.fillna('').str.startswith('STOP')&T.reason.str.contains('premium')]; o=[]
for x in a.itertuples():
    D=B.day(x.day); k=D.ix.get(B.key(x)); i=D.sec(x.t_out)
    if k is not None and i+600<D.bid.shape[1]:
        u,v=D.bid[k,i],D.bid[k,i+600]
        if u>0 and v>0: o.append((v/u-1)*100)
print('13 after stops',len(o),round(np.mean(o),1))
N=~T.book.str.contains('conductor|trial_'); s=T[N].groupby('book').size().sort_values(ascending=False).head(14); print(s.to_dict())
z=T[(T.day=='2026-12-08')&(T.book=='apex_edge')&(T.strike==26050)&(T.rr=='PE')].iloc[0]; D=B.day(z.day); k=D.ix[B.key(z)]; i=D.sec(z.t_in); print('01/07 8 Dec asks around the buy',[round(float(v),2) for v in D.ask[k,i-3:i+5]],'saved',z.ask)
c=T[(T.book=='c20_9y')&(T.day>='2026-10-28')]; print('c20_9y mean expiry/other real',c[c.dte==0].real_net.mean().round(2),c[c.dte>0].real_net.mean().round(2))
